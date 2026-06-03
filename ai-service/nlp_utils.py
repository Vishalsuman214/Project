import re
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import spacy
from dateutil import parser as date_parser
import calendar

# Load spaCy model (will be downloaded if not present)
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    # If model not found, we'll handle it in the service
    nlp = None

class ReminderParser:
    """Parse natural language text to extract reminder information"""

    def __init__(self):
        self.time_keywords = {
            'tomorrow': 1,
            'today': 0,
            'next week': 7,
            'next month': 30,
            'in a week': 7,
            'in two weeks': 14,
            'in a month': 30,
            'at': None,  # Special case for specific times
            'on': None,  # Special case for dates
        }

        self.time_units = {
            'minute': 'minutes',
            'minutes': 'minutes',
            'hour': 'hours',
            'hours': 'hours',
            'day': 'days',
            'days': 'days',
            'week': 'weeks',
            'weeks': 'weeks',
            'month': 'months',
            'months': 'months',
        }

    def parse_reminder_text(self, text: str) -> Dict[str, Any]:
        """
        Parse natural language text to extract reminder details
        Returns: {
            'title': str,
            'description': str,
            'reminder_time': datetime or None,
            'confidence': float (0-1)
        }
        """
        text = text.lower().strip()

        # Extract time information
        reminder_time = self._extract_datetime(text)
        time_removed_text = self._remove_time_references(text)

        # Extract title and description
        title, description = self._extract_title_description(time_removed_text)

        # Calculate confidence score
        confidence = self._calculate_confidence(text, reminder_time, title)

        return {
            'title': title,
            'description': description,
            'reminder_time': reminder_time,
            'confidence': confidence
        }

    def _extract_datetime(self, text: str) -> Optional[datetime]:
        """Extract datetime from text using various methods"""
        now = datetime.now()

        # Try spaCy NER if available
        if nlp:
            doc = nlp(text)
            for ent in doc.ents:
                if ent.label_ in ['DATE', 'TIME']:
                    try:
                        parsed_date = date_parser.parse(ent.text, fuzzy=True)
                        if parsed_date.date() == now.date():
                            # If only date mentioned and it's today, combine with current time
                            return now.replace(hour=9, minute=0, second=0, microsecond=0)
                        elif parsed_date < now:
                            # If date is in the past, assume next year
                            parsed_date = parsed_date.replace(year=now.year + 1)
                        return parsed_date
                    except:
                        continue

        # Fallback to regex patterns
        return self._extract_datetime_regex(text, now)

    def _extract_datetime_regex(self, text: str, now: datetime) -> Optional[datetime]:
        """Extract datetime using regex patterns"""

        # Pattern for "at X:XX" or "at X XX"
        time_pattern = r'at\s+(\d{1,2})(?::(\d{2}))?\s*(am|pm)?'
        match = re.search(time_pattern, text, re.IGNORECASE)
        if match:
            hour = int(match.group(1))
            minute = int(match.group(2)) if match.group(2) else 0
            ampm = match.group(3).lower() if match.group(3) else None

            if ampm == 'pm' and hour != 12:
                hour += 12
            elif ampm == 'am' and hour == 12:
                hour = 0

            return now.replace(hour=hour, minute=minute, second=0, microsecond=0)

        # Pattern for "in X minutes/hours/days"
        duration_pattern = r'in\s+(\d+)\s+(minute|hour|day|week)s?'
        match = re.search(duration_pattern, text, re.IGNORECASE)
        if match:
            amount = int(match.group(1))
            unit = match.group(2).lower() + 's'
            if unit in self.time_units:
                delta = timedelta(**{unit: amount})
                return now + delta

        # Check for keywords
        for keyword, days in self.time_keywords.items():
            if keyword in text:
                if days is not None:
                    return now.replace(hour=9, minute=0, second=0, microsecond=0) + timedelta(days=days)
                # Special handling for "at" and "on" keywords
                if keyword == 'at':
                    # Look for time after "at"
                    time_match = re.search(r'at\s+(\d{1,2})(?::(\d{2}))?', text)
                    if time_match:
                        hour = int(time_match.group(1))
                        minute = int(time_match.group(2)) if time_match.group(2) else 0
                        return now.replace(hour=hour, minute=minute, second=0, microsecond=0)

        return None

    def _remove_time_references(self, text: str) -> str:
        """Remove time-related words from text"""
        time_words = [
            'tomorrow', 'today', 'next week', 'next month', 'in a week',
            'in two weeks', 'in a month', 'at', 'on', 'in', 'minutes', 'hours',
            'days', 'weeks', 'months', 'am', 'pm', r'\d{1,2}:\d{2}', r'\d{1,2}'
        ]

        for word in time_words:
            text = re.sub(r'\b' + word + r'\b', '', text, flags=re.IGNORECASE)

        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    def _extract_title_description(self, text: str) -> tuple[str, str]:
        """Extract title and description from cleaned text"""
        sentences = re.split(r'[.!?]', text)
        title = sentences[0].strip() if sentences else text.strip()

        # If title is too long, truncate and use rest as description
        if len(title) > 100:
            words = title.split()
            title = ' '.join(words[:5])  # First 5 words as title
            description = ' '.join(words[5:]) if len(words) > 5 else ""
        else:
            description = ' '.join(sentences[1:]).strip() if len(sentences) > 1 else ""

        return title, description

    def _calculate_confidence(self, original_text: str, reminder_time: Optional[datetime], title: str) -> float:
        """Calculate confidence score for the parsing"""
        confidence = 0.5  # Base confidence

        # Higher confidence if we found a time
        if reminder_time:
            confidence += 0.3

        # Higher confidence if we have a clear title
        if title and len(title) > 3:
            confidence += 0.2

        # Lower confidence if text is very short
        if len(original_text) < 10:
            confidence -= 0.2

        return min(max(confidence, 0.0), 1.0)

# Global parser instance
parser = ReminderParser()
