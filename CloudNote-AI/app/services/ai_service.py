"""AI Service layer.

Provides AI-powered text analysis with two modes:
1. OpenAI mode: Uses GPT API for high-quality results (requires API key).
2. Demo mode: Uses local NLP algorithms (no external dependencies).

This dual-mode design ensures the project runs out of the box
while demonstrating real AI integration capabilities.
"""

import os
import re
import math
import hashlib
from collections import Counter
from typing import List

# Chinese and English stop words for keyword extraction
STOP_WORDS = {
    # English
    "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "by", "from", "is", "are", "was", "were", "be", "been",
    "being", "have", "has", "had", "do", "does", "did", "will", "would",
    "could", "should", "may", "might", "must", "can", "this", "that",
    "these", "those", "i", "you", "he", "she", "it", "we", "they",
    "what", "which", "who", "when", "where", "why", "how", "all", "each",
    "every", "some", "any", "few", "more", "most", "other", "into",
    "through", "during", "before", "after", "above", "below", "up",
    "down", "out", "off", "over", "under", "again", "then", "once",
    # Chinese
    "的", "了", "在", "是", "我", "有", "和", "就", "不", "人", "都",
    "一", "一个", "上", "也", "很", "到", "说", "要", "去", "你",
    "会", "着", "没有", "看", "好", "自己", "这", "那", "它", "他",
    "她", "们", "与", "为", "以", "及", "或", "但", "而", "且",
    "如果", "因为", "所以", "但是", "不过", "然后", "现在", "可以",
}


class AIService:
    """AI service with OpenAI integration and local fallback.

    Attributes:
        is_enabled: Whether OpenAI API is configured.
        engine: Current processing engine name ("openai" or "local").
    """

    def __init__(self):
        self.api_key = os.environ.get("OPENAI_API_KEY", "")
        self.model = os.environ.get("AI_MODEL", "gpt-3.5-turbo")
        self.is_enabled = bool(self.api_key)
        self.engine = "openai" if self.is_enabled else "local"
        self._client = None

        if self.is_enabled:
            try:
                from openai import OpenAI

                self._client = OpenAI(api_key=self.api_key)
            except ImportError:
                self.is_enabled = False
                self.engine = "local"

    def summarize(self, title: str, content: str) -> str:
        """Generate a summary of the note content.

        OpenAI mode: Uses GPT to generate an abstractive summary.
        Local mode: Uses extractive summarization (sentence scoring).

        Args:
            title: Note title for context.
            content: Note content to summarize.

        Returns:
            Summary string (2-3 sentences).
        """
        if self.is_enabled and self._client:
            return self._openai_summarize(title, content)
        return self._local_summarize(title, content)

    def extract_keywords(self, title: str, content: str, top_n: int = 10) -> List[str]:
        """Extract keywords from the note.

        OpenAI mode: Uses GPT for semantic keyword extraction.
        Local mode: Uses TF (term frequency) based extraction.

        Args:
            title: Note title.
            content: Note content.
            top_n: Maximum number of keywords to return.

        Returns:
            List of keyword strings.
        """
        if self.is_enabled and self._client:
            return self._openai_keywords(title, content, top_n)
        return self._local_keywords(content, top_n)

    def suggest_tags(self, title: str, content: str) -> List[str]:
        """Suggest tags based on note content.

        Args:
            title: Note title.
            content: Note content.

        Returns:
            List of suggested tag names (max 5).
        """
        if self.is_enabled and self._client:
            return self._openai_tags(title, content)
        return self._local_tags(content)

    def improve_writing(self, content: str) -> List[str]:
        """Generate writing improvement suggestions.

        OpenAI mode: Uses GPT to analyze and suggest improvements.
        Local mode: Uses rule-based checks (passive voice, long sentences, etc.).

        Args:
            content: Text to analyze.

        Returns:
            List of suggestion strings.
        """
        if self.is_enabled and self._client:
            return self._openai_improve(content)
        return self._local_improve(content)

    # --- OpenAI implementations ---

    def _openai_summarize(self, title: str, content: str) -> str:
        """Use OpenAI API for abstractive summarization."""
        prompt = (
            f"Please summarize the following note in 2-3 concise sentences.\n\n"
            f"Title: {title}\n\nContent: {content[:3000]}"
        )
        response = self._client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are a helpful assistant that summarizes notes concisely."},
                {"role": "user", "content": prompt},
            ],
            max_tokens=200,
            temperature=0.3,
        )
        return response.choices[0].message.content.strip()

    def _openai_keywords(self, title: str, content: str, top_n: int) -> List[str]:
        """Use OpenAI API for keyword extraction."""
        prompt = (
            f"Extract the {top_n} most important keywords from this text. "
            f"Return them as a comma-separated list.\n\n{content[:2000]}"
        )
        response = self._client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You extract keywords. Return only a comma-separated list."},
                {"role": "user", "content": prompt},
            ],
            max_tokens=100,
            temperature=0.2,
        )
        keywords = [k.strip() for k in response.choices[0].message.content.split(",")]
        return keywords[:top_n]

    def _openai_tags(self, title: str, content: str) -> List[str]:
        """Use OpenAI API for tag suggestions."""
        prompt = (
            f"Suggest 5 concise tags (1-3 words each) for categorizing this note. "
            f"Return as a comma-separated list.\n\n"
            f"Title: {title}\nContent: {content[:1500]}"
        )
        response = self._client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You suggest tags for notes. Return only a comma-separated list."},
                {"role": "user", "content": prompt},
            ],
            max_tokens=80,
            temperature=0.4,
        )
        tags = [t.strip() for t in response.choices[0].message.content.split(",")]
        return tags[:5]

    def _openai_improve(self, content: str) -> List[str]:
        """Use OpenAI API for writing suggestions."""
        prompt = (
            f"Analyze this text and provide 3-5 specific writing improvement suggestions. "
            f"Return each suggestion on a new line.\n\n{content[:2000]}"
        )
        response = self._client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are a writing coach. Provide actionable suggestions."},
                {"role": "user", "content": prompt},
            ],
            max_tokens=300,
            temperature=0.5,
        )
        suggestions = [s.strip() for s in response.choices[0].message.content.split("\n") if s.strip()]
        return suggestions[:5]

    # --- Local (demo mode) implementations ---

    def _local_summarize(self, title: str, content: str) -> str:
        """Extractive summarization using sentence frequency scoring.

        Algorithm:
        1. Split content into sentences.
        2. Score each sentence by sum of word frequencies.
        3. Select top N sentences, preserving original order.
        """
        sentences = self._split_sentences(content)
        if len(sentences) <= 3:
            return content[:500]

        # Calculate word frequencies (excluding stop words)
        word_freq = Counter()
        words = self._tokenize(content)
        for word in words:
            if word.lower() not in STOP_WORDS and len(word) > 1:
                word_freq[word.lower()] += 1

        # Score sentences
        sentence_scores = {}
        for i, sentence in enumerate(sentences):
            score = 0
            sent_words = self._tokenize(sentence)
            for word in sent_words:
                score += word_freq.get(word.lower(), 0)
            # Normalize by sentence length to avoid bias toward long sentences
            sentence_scores[i] = score / max(len(sent_words), 1)

        # Select top 3 sentences
        top_indices = sorted(sentence_scores, key=sentence_scores.get, reverse=True)[:3]
        top_indices.sort()  # Preserve original order

        summary = " ".join(sentences[i] for i in top_indices)
        return summary

    def _local_keywords(self, content: str, top_n: int) -> List[str]:
        """TF-based keyword extraction.

        Algorithm:
        1. Tokenize content.
        2. Filter stop words.
        3. Rank by term frequency.
        4. Return top N keywords.
        """
        words = self._tokenize(content)
        word_freq = Counter()

        for word in words:
            lower = word.lower()
            if lower not in STOP_WORDS and len(word) > 1:
                word_freq[lower] += 1

        # Also extract bigrams (two-word phrases)
        bigrams = []
        for i in range(len(words) - 1):
            w1, w2 = words[i].lower(), words[i + 1].lower()
            if w1 not in STOP_WORDS and w2 not in STOP_WORDS and len(w1) > 1 and len(w2) > 1:
                bigrams.append(f"{w1} {w2}")

        bigram_freq = Counter(bigrams)

        # Combine unigrams and bigrams
        all_keywords = []
        for word, freq in word_freq.most_common(top_n * 2):
            if freq >= 2:
                all_keywords.append(word)
        for phrase, freq in bigram_freq.most_common(top_n):
            if freq >= 2:
                all_keywords.append(phrase)

        return all_keywords[:top_n] if all_keywords else list(word_freq.most_common(top_n))

    def _local_tags(self, content: str) -> List[str]:
        """Generate tag suggestions from top keywords."""
        keywords = self._local_keywords(content, 10)
        # Pick the most meaningful ones as tags
        return keywords[:5] if keywords else ["untagged"]

    def _local_improve(self, content: str) -> List[str]:
        """Rule-based writing improvement suggestions.

        Checks for common writing issues:
        - Overly long sentences (>40 words)
        - Excessive use of passive voice markers
        - Repeated words
        - Missing punctuation
        """
        suggestions = []
        sentences = self._split_sentences(content)

        # Check for long sentences
        long_sentences = [s for s in sentences if len(s.split()) > 40]
        if long_sentences:
            suggestions.append(
                f"Found {len(long_sentences)} sentence(s) over 40 words. "
                "Consider breaking them into shorter sentences for readability."
            )

        # Check for passive voice indicators (English)
        passive_markers = re.findall(
            r"\b(was|were|been|being|is|are)\s+\w+ed\b", content, re.IGNORECASE
        )
        if len(passive_markers) > 3:
            suggestions.append(
                f"Found {len(passive_markers)} passive voice constructions. "
                "Consider using active voice for stronger writing."
            )

        # Check for word repetition
        words = [w.lower() for w in self._tokenize(content) if len(w) > 3]
        word_counts = Counter(words)
        repeated = [(w, c) for w, c in word_counts.most_common(5) if c > 5]
        if repeated:
            repeated_words = ", ".join(f"'{w}' ({c}x)" for w, c in repeated)
            suggestions.append(
                f"Some words appear frequently: {repeated_words}. "
                "Consider using synonyms to improve variety."
            )

        # Check average sentence length
        if sentences:
            avg_len = sum(len(s.split()) for s in sentences) / len(sentences)
            if avg_len > 25:
                suggestions.append(
                    f"Average sentence length is {avg_len:.0f} words. "
                    "The ideal range is 15-20 words for clear communication."
                )

        # Check for missing capitalization
        lower_start = [s for s in sentences if s and s[0].islower()]
        if lower_start:
            suggestions.append(
                f"Found {len(lower_start)} sentence(s) starting with lowercase. "
                "Check capitalization at the beginning of sentences."
            )

        if not suggestions:
            suggestions.append("Your writing looks good! No major issues detected by the rule-based checker.")

        return suggestions

    # --- Helper methods ---

    def _split_sentences(self, text: str) -> List[str]:
        """Split text into sentences, handling both English and Chinese."""
        # Handle Chinese sentence endings
        text = re.sub(r"([。！？])", r"\1\n", text)
        # Handle English sentence endings
        sentences = re.split(r"[.!?]+\s+|\n+", text)
        return [s.strip() for s in sentences if s.strip() and len(s.strip()) > 2]

    def _tokenize(self, text: str) -> List[str]:
        """Tokenize text into words.

        Handles both English (space-separated) and basic Chinese tokenization.
        """
        # Extract English words
        words = re.findall(r"[a-zA-Z]+", text)
        # Extract Chinese characters (2+ consecutive as one token)
        chinese_tokens = re.findall(r"[\u4e00-\u9fff]{2,}", text)
        words.extend(chinese_tokens)
        return words
