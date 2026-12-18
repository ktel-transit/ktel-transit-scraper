
def get_text(url: str)-> str:
    import requests
    """
    Tries to retrieve the text of a given url using requests.

    Returns:
        str: requests.get(url).text, or None if status code was not 200
    """
    response = requests.get(url)
    if response.status_code != 200:
        print("ERROR: No text retrieved from url =", url)
        return None
    return response.text


def extract_first_tag_text(text: str, tag: str) -> str | None:
    from io import BytesIO
    from lxml import etree
    context = etree.iterparse(BytesIO(text.encode("utf-8")), events=("end",), tag=tag, html=True)
    for _, elem in context:
        title = "".join(elem.itertext()).strip()
        if title:
            return title
    print("ERROR: Could not find tag =", tag)
    return None