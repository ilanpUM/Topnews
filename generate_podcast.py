import json
import os
from datetime import datetime
from utils import fetch_rss_entries, summarize_with_gemini, generate_tts_audio
from pydub import AudioSegment
from dotenv import load_dotenv

load_dotenv()

def main():
    with open('config.json', 'r') as f:
        config = json.load(f)
        
    print("Fetching RSS entries...")
    entries = fetch_rss_entries(config['feeds'])
    
    if not entries:
        print("No new stories found in the last 24 hours.")
        return
        
    print(f"Found {len(entries)} stories. Selecting and summarizing top 8-10...")
    summaries = summarize_with_gemini(entries)
    
    if not summaries:
        print("Failed to generate summaries.")
        return
        
    # Prepare script for TTS
    full_script = f"Welcome to the Daily Tech News Summary for {datetime.now().strftime('%B %d, %Y')}. Here are today's top stories.\n\n"
    
    for i, s in enumerate(summaries, 1):
        full_script += f"Story number {i}: {s['title']}\n"
        full_script += f"{s['content']}\n\n"
        
    full_script += "That's all for today. Thank you for listening."
    
    # OpenAI TTS has a 4096 character limit per request. 
    # We might need to split the script into chunks if it's too long.
    # 10 stories with 200 words each + implications will likely exceed 4096 chars.
    
    print("Generating TTS audio (splitting into chunks)...")
    chunks = [full_script[i:i+4000] for i in range(0, len(full_script), 4000)]
    audio_files = []
    
    for i, chunk in enumerate(chunks):
        chunk_file = f"chunk_{i}.mp3"
        generate_tts_audio(chunk, chunk_file, voice=config['podcast_settings']['voice'])
        audio_files.append(chunk_file)
        
    # Combine chunks using pydub
    print("Combining audio chunks...")
    combined = AudioSegment.empty()
    for file in audio_files:
        combined += AudioSegment.from_mp3(file)
        os.remove(file) # Clean up chunk
        
    output_filename = f"podcast_{datetime.now().strftime('%Y%m%d')}.mp3"
    combined.export(output_filename, format="mp3")
    print(f"Podcast generated: {output_filename}")
    
    # TODO: Update podcast.xml (RSS feed)
    update_rss_feed(output_filename, config['podcast_settings'])

def update_rss_feed(audio_filename, settings):
    # Basic RSS 2.0 structure for podcast
    # In a real scenario, this would be more detailed and handle multiple episodes.
    rss_template = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd">
  <channel>
    <title>{settings['title']}</title>
    <description>{settings['description']}</description>
    <link>https://github.com/ilan/daily-tech-podcast</link>
    <language>en-us</language>
    <itunes:author>{settings['author']}</itunes:author>
    <item>
      <title>Tech News Summary - {datetime.now().strftime('%Y-%m-%d')}</title>
      <enclosure url="https://ilan.github.io/daily-tech-podcast/{audio_filename}" length="0" type="audio/mpeg"/>
      <pubDate>{datetime.now().strftime('%a, %d %b %Y %H:%M:%S GMT')}</pubDate>
    </item>
  </channel>
</rss>
"""
    with open('podcast.xml', 'w') as f:
        f.write(rss_template)
    print("RSS feed updated (podcast.xml).")

if __name__ == "__main__":
    main()
