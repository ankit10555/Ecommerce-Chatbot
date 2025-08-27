import pandas as pd
import chromadb
import streamlit
from dotenv import load_dotenv

from chromadb.utils import embedding_functions
from pathlib import Path
from groq import Groq
import os





load_dotenv()


chroma_client=chromadb.Client()
collection_name_faq="faqs"
llm=Groq(api_key=os.environ.get("GROQ_API_KEY"))
ef=embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

faq_path=Path(__file__).parent / "resource/faq_data.csv"


def ingest_faq_data(path):
    if collection_name_faq not in [c.name for c in chroma_client.list_collections()]:
        print("Ingesting faq data from collection ")
        collection=chroma_client.get_or_create_collection(name=collection_name_faq,
                                               embedding_function=ef)
        df=pd.read_csv(path)
        docs=df["question"].to_list()
        metadata=[{"Answer":ans} for ans in df['answer'].to_list()]
        ids=[f"id_{i}" for i in range(len(docs))]
        collection.add(
            documents=docs,
            metadatas= metadata,
            ids=ids
        )

        print(f"FAQ Data successfully ingested in collection {collection.name}")
    else:
        print(f"FAQ Data already ingested in collection")



def get_relevant_qa(query):
    collection=chroma_client.get_collection(collection_name_faq)
    results=collection.query(
        query_texts=query,
        n_results=2)
    return results

def faq_chain(query):
    result=get_relevant_qa(query)
    print(result)
    context=''.join(r.get('Answer') for r in result['metadatas'][0])
    answer = generate_answer(query,context)
    return answer

def generate_answer(query,context):
    prompt=f'''Given the Question and the Context below,generate the answer based on the Context.
    If you dont find the answer in the Context say "I Dont Know". 
    Do not make up things


    Question: {query}
    Context: {context}
    '''

    answer = llm.chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        model=os.environ["GROQ_MODEL"]

    )

    return answer.choices[0].message.content



if __name__ == "__main__":
    print(faq_path)
    ingest_faq_data(faq_path)
    query=("what is your return policy")
    print(get_relevant_qa(query))
    answer=faq_chain(query)

    print(answer)
