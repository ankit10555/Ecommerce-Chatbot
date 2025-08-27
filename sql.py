
import sqlite3
from groq import Groq
import re
from dotenv import load_dotenv
import pandas as pd
from pathlib import Path
import os



load_dotenv()

groq_model=os.getenv('GROQ_MODEL')

client_sql=Groq()


sql_prompt = """You are an expert in understanding the database schema and generating SQL queries for a natural language question pertaining to the data you have. The schema is provided in the schema tags.

<schema>
table: product

fields:
product_link - string (hyperlink to product)
title - string (name of the product)
brand - string (brand of the product)
price - integer (price of the product in Indian Rupees)
discount - float (discount on the product. 10 percent discount is represented as 0.1, 20 percent as 0.2)
avg_rating - float (average rating of the product. Range 0-5, 5 is the highest.)
total_ratings - integer (total number of ratings for the product)
</schema>

Make sure whenever you try to search for the brand name, the name can be in any case. So, make sure to use %LIKE% to find the brand in condition. Never use "ILIKE".
Create a single SQL query for the question provided.
The query should have all the fields in SELECT clause (i.e. SELECT *).
Just the SQL query is needed, nothing more. Always provide the SQL in between the <SQL></SQL> tags."""

def generate_sql_query(question):


    answer = client_sql.chat.completions.create(
        messages=[
            {
                "role": "system",
                "content": sql_prompt
            },
            {
                "role": "user",
                "content": question
            }
        ],
        model=os.environ["GROQ_MODEL"],

        temperature = 0.2
    )
    return answer.choices[0].message.content

def sql_chain(question):
    sql_query=generate_sql_query(question)
    print(sql_query)
    matches = re.findall(r"<SQL>(.*?)</SQL>",sql_query,re.DOTALL)
    print(matches)
    print(len(matches))
    print(matches)
    if len(matches)==0:
        return "Sorry,the llm cannot generate a SQL query for this question."

    response=run_query(matches[0].strip())
    if response is None:
        return "Sorry there was a problem in the query."

    context=response.to_dict(orient='records')
    answer=data_comprehension(question,context)
    print(answer)
    return answer






def run_query(query):
    if query.strip().upper().startswith('SELECT'):
        path=Path(__file__).parent/"db.sqlite"
        print(path)
        with sqlite3.connect(path) as connection:
            df=pd.read_sql_query(query, connection)
            return df


comprehension_prompt = """You are an expert in understanding the context of the question and replying based on the data pertaining 
to the question provided. You will be provided with Question: and Data:. The data will be in the form of an array or a dataframe or dict. 
Reply based on only the data provided as Data for answering the question asked as Question. Do not write anything like 'Based on the data'. 
The Data would always be in context to the question asked. For example is the question is "What is the average rating?" and data is "4.3". 
There can also be cases where you are given an entire dataframe in the Data: field. Always remember that the data field contains the answer. 
Product title, price in indian rupees, discount, and rating, and then product link. Take care that all the products are listed in list form.Dont add any thing extra from your side

For example:
1. Campus Women Running Shoes: Rs. 1104 (35 percent off), Rating: 4.4 <link>
2. Campus Women Running Shoes: Rs. 1104 (35 percent off), Rating: 4.4 <link>
3. Campus Women Running Shoes: Rs. 1104 (35 percent off), Rating: 4.4 <link>
"""

def data_comprehension(question,context):
    chat_completion = client_sql.chat.completions.create(
        messages=[
            {
                "role": "system",
                "content": comprehension_prompt
            },
            {
                "role": "user",
                "content": f"Question:{question} Data:{context}"
            }
        ],
        model=os.environ["GROQ_MODEL"],
        #max_tokens=1024,
        temperature=0.2
    )
    print(chat_completion)
    return chat_completion.choices[0].message.content


if __name__ == '__main__':
    question="show me adidas shoes price below 3000"
    answer=sql_chain(question)
    print(answer)

