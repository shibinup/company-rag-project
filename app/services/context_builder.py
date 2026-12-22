def build_context(chunks: list[dict]) -> str:

    context_parts = []

    for index, chunk in enumerate(chunks, start=1):

        text = chunk["text"]

        context_parts.append(
            f"""
        
            {text}
            """
        )

    return "\n\n".join(context_parts)