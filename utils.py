import trafilatura
import requests
import feedparser
from datetime import datetime, timedelta
import json
import os
from dotenv import load_dotenv
import google.generativeai as genai
from openai import OpenAI

load_dotenv()

def fetch_rss_entries(feed_urls, hours_back=24):
    """Fetch entries from multiple RSS feeds published in the last X hours."""
    all_entries = []
    now = datetime.now()
    cutoff = now - timedelta(hours=hours_back)
    
    for url in feed_urls:
        feed = feedparser.parse(url)
        for entry in feed.entries:
            # Handle different date formats in RSS
            published_parsed = entry.get('published_parsed') or entry.get('updated_parsed')
            if published_parsed:
                pub_date = datetime(*published_parsed[:6])
                if pub_date > cutoff:
                    all_entries.append({
                        'title': entry.get('title'),
                        'link': entry.get('link'),
                        'published': pub_date,
                        'source': feed.feed.get('title', url)
                    })
    return all_entries

def extract_article_text(url):
    """Extract full text from a URL using trafilatura."""
    downloaded = trafilatura.fetch_url(url)
    if downloaded:
        text = trafilatura.extract(downloaded)
        return text
    return None

def summarize_with_gemini(stories, model_name="gemini-1.5-flash"):
    """Use Gemini to select and summarize stories."""
    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
    model = genai.GenerativeModel(model_name)
    
    # Prompt for selecting the best 8-10 stories
    selection_prompt = f"Given these tech news stories from the last 24 hours, select the top 8-10 most significant ones for a tech professional's daily summary. Provide a JSON list of the URLs only, like ['url1', 'url2'].\n\n"
    for s in stories:
        selection_prompt += f"- {s['title']} ({s['link']})\n"
    
    try:
        response = model.generate_content(selection_prompt)
        # Attempt to find JSON in the response
        text = response.text
        start = text.find('[')
        end = text.rfind(']') + 1
        if start != -1 and end != -1:
            selected_links = json.loads(text[start:end])
        else:
            # Fallback to line-by-line parsing
            selected_links = [line.strip() for line in text.split('\n') if 'http' in line]
    except Exception as e:
        print(f"Error during story selection: {e}")
        selected_links = [s['link'] for s in stories[:10]] # Fallback to first 10
    
    selected_stories = [s for s in stories if any(link in s['link'] for link in selected_links)]
    
    final_summaries = []
    for s in selected_stories[:10]: # Limit to 10 max
        try:
            content = extract_article_text(s['link'])
            if not content:
                print(f"Skipping {s['title']} - No content extracted.")
                continue
                
            summary_prompt = f"""
            Article Title: {s['title']}
            Article Content: {content[:5000]}
            
            Task: Create exactly a 200-word executive summary and a separate section for the 'Implication' of this story.
            Format:
            Summary: [Exactly 200 words]
            Implication: [1-2 sentences on why this matters to tech professionals]
            """
            
            summary_resp = model.generate_content(summary_prompt)
            final_summaries.append({
                'title': s['title'],
                'content': summary_resp.text
            })
        except Exception as e:
            print(f"Error summarizing {s['title']}: {e}")
            continue
        
    return final_summaries

def generate_tts_audio(text, output_path, voice="alloy"):
    """Generate audio from text using OpenAI TTS."""
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    response = client.audio.speech.create(
        model="tts-1",
        voice=voice,
        input=text
    )
    response.stream_to_file(output_path)
