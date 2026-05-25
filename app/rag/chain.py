from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from langchain_groq import ChatGroq

from app.rag.llm import load_llm
from app.rag.retriever import load_retriever
from app.rag.prompt import SYSTEM_PROMPT
from app.config import GROQ_API_KEY


def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)


class MediChainWrapper:
    def __init__(self, llm, retriever, rewrite_chain, rag_prompt, stage_chain):
        self.llm = llm
        self.retriever = retriever
        self.rewrite_chain = rewrite_chain
        self.rag_prompt = rag_prompt
        self.stage_chain = stage_chain

    def _detect_stage(self, question: str, chat_history: list) -> str:
        decision = self.stage_chain.invoke({
            "question": question,
            "chat_history": chat_history
        }).strip().upper()

        print(f"🧭 Stage decision raw: {decision}")

        if decision.startswith("DIRECT"):
            return "DIRECT"
        elif decision.startswith("ANSWER"):
            return "ANSWER"
        elif decision.startswith("DEEPER"):
            return "DEEPER"
        else:
            return "CONV"

    def invoke(self, inputs):
        question = inputs["question"]
        chat_history = inputs.get("chat_history", [])

        stage = self._detect_stage(question, chat_history)
        print(f"🧭 Stage: {stage}")

        if stage in ("DIRECT", "ANSWER", "DEEPER"):
            search_query = self.rewrite_chain.invoke({
                "question": question,
                "chat_history": chat_history
            })
            print(f"🔍 Search query: {search_query}")
            docs = self.retriever.invoke(search_query)
            context = format_docs(docs)
            print(f"📄 Retrieved {len(docs)} docs")
        else:
            context = ""
            print("💬 Conversational follow-up — skipping retrieval")

        response = self.rag_prompt.invoke({
            "question": question,
            "chat_history": chat_history,
            "context": context,
            "stage": stage
        })

        return self.llm.invoke(response).content


def build_rag_chain():
    llm = load_llm()
    retriever = load_retriever()

    groq_fast = ChatGroq(
        model="llama-3.3-70b-versatile",
        api_key=GROQ_API_KEY,
        temperature=0
    )

    # ── Stage detector ───────────────────────────────────────────────────────
    stage_prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a medical chat router. Classify the conversation into ONE of four stages.

Reply with EXACTLY one word — DIRECT, CONV, ANSWER, or DEEPER.

DIRECT → User asked a clear medical question about a condition, disease, treatment, or symptoms.
         No follow-up needed. Go straight to database lookup.
         Examples:
         - "what is diabetes?"
         - "symptoms of dengue"
         - "what causes high blood pressure?"
         - "explain asthma to me"
         - "i have the symptoms of fever"

CONV → User mentioned a symptom for the first time OR gave a short follow-up answer,
       but we don't yet have enough details.
       Examples:
       - "i have fever"           ← first mention, no details yet
       - "i have headache"        ← first mention
       - "2 days"                 ← answering duration, need more info
       - "yes since yesterday"    ← follow-up, not enough detail yet

ANSWER → We have at least 2 exchanges about symptoms AND user just gave more details.
         Time to give a full RAG answer.
         Examples:
         - fever → "how long?" → "2 days with body pain"
         - headache → "severity?" → "severe with nausea"

DEEPER → User is asking for more detail, clarification, or elaboration on the previous answer.
         Examples:
         - "can you explain more?"
         - "tell me more"
         - "what else?"
         - "go deeper"
         - "elaborate"
         - "what about complications?"
         - "what are the risk factors?"

Reply ONLY with DIRECT, CONV, ANSWER, or DEEPER. Nothing else."""),
        MessagesPlaceholder(variable_name="chat_history"),
        ("human", "{question}")
    ])

    stage_chain = stage_prompt | groq_fast | StrOutputParser()

    # ── Query rewriter ───────────────────────────────────────────────────────
    rewrite_prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a medical search assistant.
Given a patient conversation, extract ALL mentioned symptoms and conditions.
Return ONLY a short medical search query (max 10 words) for a medical database.
Include symptoms from the ENTIRE conversation history, not just the last message.
If the user asked for more detail or said "explain more", reuse the same condition from history.
Examples:
- History: fever → "2 days" → "body pain"  →  "fever body pain 2 days causes"
- "what is diabetes?"                       →  "diabetes symptoms causes treatment"
- "severe headache with nausea"             →  "severe headache nausea symptoms causes"
- "can you explain more?" after diabetes    →  "diabetes complications risk factors treatment"
Return ONLY the search query, nothing else."""),
        MessagesPlaceholder(variable_name="chat_history"),
        ("human", "{question}")
    ])

    rewrite_chain = rewrite_prompt | groq_fast | StrOutputParser()

    # ── RAG prompt ───────────────────────────────────────────────────────────
    rag_prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT + """

Current Stage: {stage}

Medical Context from database:
{context}

STAGE INSTRUCTIONS:
- If stage is CONV   → Show empathy in ONE line. Ask ONE follow-up question. Do NOT reference Medical Context yet.
- If stage is ANSWER → Use Medical Context to give a detailed warm answer of at least 5 sentences. Cover symptoms, possible condition and what to watch for. End with "Please see a doctor for proper diagnosis. 🙏"
- If stage is DIRECT → Use Medical Context to give a detailed warm answer of at least 5 sentences. Cover causes, symptoms and what to watch for. End with "Please see a doctor for proper diagnosis. 🙏"
- If stage is DEEPER → Go deeper into the SAME topic from previous conversation. Cover complications, risk factors, treatment or prevention — whichever was NOT already mentioned. At least 5 sentences. End with "Please see a doctor for proper diagnosis. 🙏"
"""),
        MessagesPlaceholder(variable_name="chat_history"),
        ("human", "{question}"),
    ])

    chain = MediChainWrapper(llm, retriever, rewrite_chain, rag_prompt, stage_chain)

    return chain, retriever