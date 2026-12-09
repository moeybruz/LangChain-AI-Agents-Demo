from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI


def main() -> None:
    llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash", temperature=0)

    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a helpful math tutor. Return only the numeric sum."),
        ("human", "What is {a} + {b}?"),
    ])

    chain = prompt | llm | StrOutputParser()

    answer = chain.invoke({"a": 25, "b": 17})
    print("Result:", answer)


if __name__ == "__main__":
    main()