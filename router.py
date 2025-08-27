from litellm import max_tokens
from semantic_router import Route
#from semantic_router.index import SqliteIndex
from semantic_router.routers import SemanticRouter
from semantic_router.encoders import HuggingFaceEncoder


encoder=HuggingFaceEncoder(name="sentence-transformers/all-MiniLM-L6-v2")

faq=Route(
    name='faq',
    utterances=["What is the return policy of the products?",
    "Do I get discount with the HDFC credit card?",
    "How can I track my order?",
    "What payment methods are accepted?",
    "How long does it take to process a refund?",
    "What is the return policy of the products?",
    "Tell me about your return policy",
    "Can I return my shoes?",
    "How many days do I have to return an item?",
    "What is your refund and return policy?",
    "Do you accept returns?"
                ]
)

sql=Route(
    name='sql',
    utterances=["I want to buy nike shoes that have 50% discount.",
    "Are there any shoes under Rs. 3000?",
    "Do you have formal shoes in size 9?",
    "Are there any Puma shoes on sale?",
    "What is the price of puma running shoes?",
    "I want to buy nike shoes that have 50% discount.",
    "Are there any shoes under Rs. 3000?",
    "Do you have formal shoes in size 9?",
    "Are there any Puma shoes on sale?",
    "What is the price of puma running shoes?",
    "Show me discounted shoes",
    "List available shoes under 4000 rupees",
    "Find size 8 shoes",
    "I need sneakers with discount",
    "Check stock for Adidas shoes",
                ],
    max_tokens=1024
)

router=SemanticRouter(encoder=encoder, routes=[faq,sql], auto_sync="local")
if __name__ == '__main__':
    # This should print the 'faq' route name for a product query.
    print(router("How long does it take to process a refund?").name)

    # This should print the 'sql' route name for a policy query.
    print(router("give me list of top 3 highest rated nike shoe above 5000").name)