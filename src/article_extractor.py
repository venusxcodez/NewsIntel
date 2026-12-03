from newspaper import Article
from bs4 import BeautifulSoup
from src.logger import logger

def extract_article(url: str) -> dict:
    """
    Extracts the full text, title, authors, publish date, image, headings, and tables of an article.
    """
    try:
        logger.info(f"Downloading and parsing article from: {url}")
        article = Article(url)
        article.download()
        article.parse()
        
        authors = ", ".join(article.authors) if article.authors else "Unknown"
        publish_date = str(article.publish_date) if article.publish_date else "Unknown"
        
        # Image extraction with fallback chain
        image_url = ""
        if article.top_image:
            image_url = article.top_image
        elif article.images:
            # Pick the first image from the set
            image_url = next(iter(article.images), "")
        elif article.meta_data:
            # Try Open Graph image metadata
            og_data = article.meta_data.get("og", {})
            if isinstance(og_data, dict):
                image_url = og_data.get("image", "")
        
        if image_url:
            logger.info(f"Image extracted: {image_url[:80]}")
        else:
            logger.info("Image missing")
            
        # Structure Extraction (Headings and Tables) using BeautifulSoup
        headings = []
        tables = []
        original_paragraphs_count = 0
        try:
            if article.clean_top_node is not None:
                from lxml.html import tostring
                clean_html = tostring(article.clean_top_node, encoding='unicode')
                soup = BeautifulSoup(clean_html, 'lxml')
                
                # We need to iterate sequentially over p, h2, h3, table to preserve relative order
                for tag in soup.find_all(['p', 'h2', 'h3', 'table']):
                    if tag.name == 'p':
                        if tag.get_text(strip=True):
                            original_paragraphs_count += 1
                    elif tag.name in ['h2', 'h3']:
                        text = tag.get_text(strip=True)
                        if text:
                            headings.append({
                                "level": tag.name,
                                "text": text,
                                "after_paragraph": original_paragraphs_count
                            })
                    elif tag.name == 'table':
                        headers = []
                        rows = []
                        for th in tag.find_all('th'):
                            headers.append(th.get_text(strip=True))
                        for tr in tag.find_all('tr'):
                            if tr.find('th') and not tr.find('td'):
                                continue
                            row_data = []
                            for td in tr.find_all('td'):
                                row_data.append(td.get_text(strip=True))
                            if row_data:
                                rows.append(row_data)
                        if rows:
                            tables.append({
                                "headers": headers,
                                "rows": rows,
                                "after_paragraph": original_paragraphs_count
                            })
        except Exception as e:
            logger.error(f"Failed to extract structure (headings/tables): {e}")
        
        logger.info(f"Extracted {len(headings)} headings and {len(tables)} tables")
        logger.info(f"Author: {authors} | Publish Date: {publish_date}")
        
        return {
            "title": article.title, 
            "text": article.text,
            "authors": authors,
            "publish_date": publish_date,
            "image_url": image_url,
            "headings": headings,
            "tables": tables,
            "original_paragraphs_count": original_paragraphs_count
        }
    except Exception as exc:
        logger.error(f"An error occurred while extracting the article: {exc}")
        return None

