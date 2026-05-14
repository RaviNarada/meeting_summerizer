from src.llm import get_llm

def ask_question(db, question):
    llm = get_llm()
    try:
        # Use similarity_search_with_score to retrieve distance metrics
        results = db.similarity_search_with_score(question, k=5)
        docs = [doc for doc, score in results]

        # Calculate a simple Confidence Percentage 
        # Chroma uses L2 distance (0 is perfect match, > 1.5 is weak context)
        avg_dist = sum([score for doc, score in results]) / len(results) if results else 1.5
        confidence = max(0, min(100, int((1.0 - (avg_dist / 1.5)) * 100)))

        context = "\n\n---\n\n".join(
            [f"[Chunk {i+1}]\n{doc.page_content}" for i, doc in enumerate(docs)]
        )

        prompt = f"""You are a helpful and precise meeting assistant. 
        Use the following CONTEXT to answer the user's QUESTION naturally and conversationally. 
        If the answer is not in the context, explicitly state "I cannot find the answer in the transcript."
        Do NOT mention the word "Chunk" in your response.

        CONTEXT:
        {context}

        QUESTION:
        {question}
        """

        response = llm.invoke(prompt)
        # We now return THREE variables: answer, docs, and confidence
        return response.content, docs, confidence

    except Exception as e:
        return f"Error generating answer: {str(e)}", [], 0