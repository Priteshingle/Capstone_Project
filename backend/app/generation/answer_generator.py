
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv
import os

load_dotenv()


def get_llm():

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY not found in .env file!")

    return ChatGroq(
        model="openai/gpt-oss-120b",
        temperature=0
    )


def generate_answer(
    question: str,
    retrieved_results: list
) -> str:

    if not question.strip():
        raise ValueError("Question cannot be empty!")

    if not retrieved_results:
        return "I couldn't find relevant information in the provided company documents."

    context_parts = []

    for index, result in enumerate(retrieved_results, start=1):

        metadata = result.get("metadata", {})

        source = metadata.get("source", "Unknown source")
        page = metadata.get("page")
        start_time = metadata.get("start_time")
        end_time = metadata.get("end_time")
        timestamp = metadata.get("timestamp")

        reference = f"Source: {source}"

        if page is not None:
            reference += f" | Page: {page}"

        if start_time is not None:
            reference += f" | Video time: {start_time}s - {end_time}s"

        elif timestamp is not None:
            reference += f" | Video timestamp: {timestamp}s"

        context_parts.append(
            f"[Document {index}]\n"
            f"[{reference}]\n"
            f"Content:\n{result['content']}"
        )

    context = "\n\n".join(context_parts)

    prompt = ChatPromptTemplate.from_template("""
You are a company document question-answering assistant.

Answer the user's question using ONLY the provided context.

Rules:
1. Do not use outside knowledge.
2. Do not invent or assume information.
3. If the answer is unavailable, clearly say so.
4. Give a clear and simple answer.
5. Cite supporting documents using their document numbers, such as [Document 1].
6. Only cite documents that support the answer.
7. Do not invent source names, page numbers, or timestamps.

Context:
{context}

Question:
{question}

Answer:
""")

    llm = get_llm()

    chain = prompt | llm

    response = chain.invoke({
        "context": context,
        "question": question
    })

    return response.content
