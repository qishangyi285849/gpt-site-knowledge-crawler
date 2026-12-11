import argparse
import re
from html.parser import HTMLParser
from urllib.request import Request, urlopen

class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ('script', 'style', 'noscript'):
            self.skip += 1

    def handle_endtag(self, tag):
        if tag in ('script', 'style', 'noscript') and self.skip:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip:
            text = data.strip()
            if text:
                self.parts.append(text)

def fetch(url):
    req = Request(url, headers={'User-Agent': 'KnowledgeCrawler/1.0'})
    with urlopen(req, timeout=15) as resp:
        return resp.read().decode('utf-8', errors='ignore')

def extract_text(url):
    parser = TextExtractor()
    parser.feed(fetch(url))
    text = '\n'.join(parser.parts)
    return re.sub(r'\n{3,}', '\n\n', text).strip()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('url')
    ap.add_argument('-o', '--output', default='knowledge.md')
    args = ap.parse_args()
    text = extract_text(args.url)
    with open(args.output, 'w', encoding='utf-8') as f:
        f.write(f'# Knowledge from {args.url}\n\n{text}\n')
    print(f'Saved {len(text)} chars to {args.output}')

if __name__ == '__main__':
    main()