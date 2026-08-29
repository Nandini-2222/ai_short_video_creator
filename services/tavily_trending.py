import os
from tavily import TavilyClient

client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))


def fetch_trending_topics(category="All", region="Global"):

    if category == "All":

        query = f"""
        Today's latest trending topics in {region}.
        Include AI, Technology, Business, Education,
        Gaming, Finance, Movies and Science.
        """

    else:

        query = f"""
        Today's latest trending topics about
        {category} in {region}.
        """

    response = client.search(

        query=query,

        search_depth="advanced",

        max_results=10,

        include_answer=True,

        include_raw_content=True,

        include_images=False
    )

    return response