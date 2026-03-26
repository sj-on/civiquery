from worker import celery_app
from google_play_scraper import app as play_scraper_app, reviews, Sort
from nltk.sentiment.vader import SentimentIntensityAnalyzer
import nltk

# Initialize Sentiment Analyzer
try:
    nltk.data.find('vader_lexicon')
except LookupError:
    nltk.download('vader_lexicon')

sia = SentimentIntensityAnalyzer()

@celery_app.task(name="audit_app_task")
def audit_app_task(package_id):
    try:
        info = play_scraper_app(package_id, lang='en', country='in')
        
        # IMPROVED VERIFICATION: Check for common GOV domains anywhere in the email
        email = info.get('developerEmail', '').lower()
        gov_identifiers = ['gov.in', 'nic.in', 'mygov.in', 'digitalindia.gov.in']
        is_official = any(ext in email for ext in gov_identifiers)
        
        # SCRAPE REVIEWS for effectiveness analysis
        rvs, _ = reviews(package_id, lang='en', country='in', count=50, sort=Sort.NEWEST)
        
        total_sentiment = 0
        red_flag_keywords = ['broken', 'otp', 'worst', 'useless', 'corruption', 'bribe', 'fake']
        flags_found = 0

        for r in rvs:
            content = r['content'].lower()
            total_sentiment += sia.polarity_scores(content)['compound']
            if any(word in content for word in red_flag_keywords):
                flags_found += 1

        avg_sentiment = total_sentiment / len(rvs) if rvs else 0
        
        return {
            "package_id": package_id,
            "title": info['title'],
            "is_official": is_official,
            "rating": info['score'],
            "avg_sentiment": round(avg_sentiment, 2),
            "red_flags_in_recent": flags_found,
            "status": "Audit Complete"
        }
    except Exception as e:
        return {"error": str(e)}