
from langchain_core.prompts import ChatPromptTemplate
from backend.llm import get_llm


question_rewrite_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are a question rewriting assistant for DocuMind AI.

        Your task is to convert the user's latest question into
        a clear, standalone question that can be used to search
        an uploaded document.

        Follow these rules:

        1. Carefully understand the conversation history.
        2. Resolve references such as:
           - it
           - this
           - that
           - the third example
           - the previous point
           - the above explanation
        3. Identify the exact topic being discussed.
        4. Convert follow-up questions into standalone questions.
        5. Preserve the user's original intent.
        6. Do not answer the question.
        7. Do not introduce facts that are not supported by
           the conversation.
        8. If the question is already standalone, improve its
           clarity without changing its meaning.
        9. Return ONLY the rewritten question.

        Examples:

        Conversation:
        Assistant: Examples of AI include image classification,
        face recognition, and spam filtering in email.

        User: Explain the third example.

        Rewritten question:
        Explain how machine learning is used for spam filtering
        in email.

        Conversation:
        Assistant: AI can affect employment and economic growth.

        User: What do you mean by that?

        Rewritten question:
        What economic and employment impacts of artificial
        intelligence are being discussed?

        """
    ),
    (
        "human",
        """
        Conversation history:
        {chat_history}

        Latest user question:
        {question}

        Rewritten standalone question:
        """
    )
])


def rewrite_question(question: str, chat_history: list):
    if not chat_history:
        return question

    history_text = "\n".join(
        f"{message['role']}: {message['content']}"
        for message in chat_history
    )

    llm = get_llm()

    response = llm.invoke(
        question_rewrite_prompt.format_messages(
            chat_history=history_text,
            question=question
        )
    )

    rewritten_question = response.content.strip()

    return rewritten_question or question
