import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup
import html

def clean_html(html_text):
    if not html_text:
        return ''
    soup = BeautifulSoup(html_text, 'html.parser')
    return html.unescape(soup.get_text(separator=' ')) #&lt; → <, &amp; → &.

def iter_posts(xml_path):
    for event, elem in ET.iterparse(xml_path, events=('end',)):
        if elem.tag == 'row':  # each post is <row ... />
            yield elem.attrib
            elem.clear()

if __name__ == '__main__':
    for i, post in enumerate(iter_posts('data/Posts_small.xml')):
        if i >= 5:  # print first 5 only
            break
        body = clean_html(post.get('Body', ''))
        print("ID:", post['Id'], "Type:", post['PostTypeId'])
        print("Title:", post.get('Title', ''))
        print("Body:", body[:200], "...\n")
