"""
ml/auto_tagger.py
─────────────────
NLP auto-tagging engine using TF-IDF + Logistic Regression.
Trained on ~120 hand-crafted samples (8 categories).
Returns (predicted_category, confidence_score).
"""

import math
import re
from collections import Counter, defaultdict

_TRAINING_DATA = [
    # ── Development ──────────────────────────────────────────────────────────
    ("implemented new login feature with JWT authentication",               "Development"),
    ("fixed critical bug in payment processing module",                     "Development"),
    ("refactored database queries for better performance",                  "Development"),
    ("wrote REST API endpoints for user profile management",                "Development"),
    ("debugged production caching issue causing slow page loads",           "Development"),
    ("coded new dashboard component using React and Redux",                 "Development"),
    ("implemented full-text search functionality with Elasticsearch",       "Development"),
    ("fixed CSS styling issues on mobile and tablet views",                 "Development"),
    ("integrated Stripe payment gateway into checkout flow",                "Development"),
    ("optimised SQL queries reducing average load time by 40 percent",      "Development"),
    ("built background job processor using Celery and Redis",               "Development"),
    ("implemented WebSocket real-time notifications",                       "Development"),
    ("wrote Python script to migrate legacy data",                          "Development"),
    ("added input validation and error handling to API",                    "Development"),
    ("created microservice for email notification system",                  "Development"),
    ("programming new report generation module",                            "Development"),
    ("coding backend logic for user permissions",                           "Development"),
    ("developing new feature for file upload",                              "Development"),

    # ── Testing ───────────────────────────────────────────────────────────────
    ("wrote unit tests for authentication module using pytest",             "Testing"),
    ("performed regression testing on release 2.1 build",                  "Testing"),
    ("found and documented 5 critical bugs in staging environment",         "Testing"),
    ("created comprehensive test cases for new features",                   "Testing"),
    ("ran automated test suite and fixed 3 failing tests",                  "Testing"),
    ("QA testing of mobile application on iOS and Android",                 "Testing"),
    ("validated API responses against Swagger specification",               "Testing"),
    ("load testing with JMeter simulating 500 concurrent users",            "Testing"),
    ("code review and functional testing of pull request",                  "Testing"),
    ("end-to-end testing of checkout flow with Selenium",                   "Testing"),
    ("smoke testing after production deployment",                           "Testing"),
    ("performance benchmark testing of database queries",                   "Testing"),
    ("bug fix verification and regression check",                           "Testing"),
    ("testing integration with third party payment gateway",                "Testing"),

    # ── Meeting ───────────────────────────────────────────────────────────────
    ("weekly team standup meeting and task updates",                        "Meeting"),
    ("client call to discuss project requirements and timeline",            "Meeting"),
    ("sprint planning meeting with entire development team",                "Meeting"),
    ("one-on-one with manager to discuss performance and goals",            "Meeting"),
    ("attended tech talk on microservices architecture patterns",           "Meeting"),
    ("retrospective meeting for completed sprint 5",                        "Meeting"),
    ("requirements gathering workshop with stakeholders",                   "Meeting"),
    ("product demo and walkthrough to client representatives",              "Meeting"),
    ("sync meeting to align on project milestones",                         "Meeting"),
    ("team discussion about technical debt and refactoring strategy",       "Meeting"),
    ("kickoff meeting for new project phase",                               "Meeting"),
    ("conference call with remote team members",                            "Meeting"),

    # ── Design ────────────────────────────────────────────────────────────────
    ("created wireframes for new user onboarding interface",                "Design"),
    ("designed hi-fi mockups for mobile app checkout screen",               "Design"),
    ("worked on UI UX improvements for manager analytics dashboard",        "Design"),
    ("created design system components and tokens in Figma",               "Design"),
    ("revised color scheme typography and spacing for brand consistency",   "Design"),
    ("designed entity-relationship diagram for new database schema",        "Design"),
    ("created interactive prototype for user testing sessions",             "Design"),
    ("redesigned navigation menu for better usability",                     "Design"),
    ("created icon set and visual assets for mobile app",                   "Design"),
    ("user experience research and persona development",                    "Design"),
    ("designing responsive layout for tablet and desktop",                  "Design"),

    # ── Documentation ─────────────────────────────────────────────────────────
    ("wrote detailed API documentation for new endpoints in Swagger",       "Documentation"),
    ("updated README with installation and configuration instructions",     "Documentation"),
    ("created technical specification document for new module",             "Documentation"),
    ("documented database schema changes and migration steps",              "Documentation"),
    ("wrote user manual and help guide for admin panel",                    "Documentation"),
    ("updated project changelog for version 2.0 release",                  "Documentation"),
    ("wrote onboarding guide for new team members",                         "Documentation"),
    ("documented deployment process and environment setup",                 "Documentation"),
    ("created architecture decision record for microservices",              "Documentation"),
    ("writing system design document for client review",                    "Documentation"),

    # ── Deployment ────────────────────────────────────────────────────────────
    ("deployed application to AWS EC2 production server",                  "Deployment"),
    ("set up CI CD pipeline with GitHub Actions and Docker",                "Deployment"),
    ("configured Docker containers and Kubernetes for staging",             "Deployment"),
    ("released version 1.5 to Google Play Store and App Store",            "Deployment"),
    ("monitored rollout and hotfixed critical issue post deployment",       "Deployment"),
    ("configured nginx reverse proxy and SSL certificate",                  "Deployment"),
    ("set up automated database backup pipeline to S3",                     "Deployment"),
    ("release management and coordination for production push",             "Deployment"),
    ("infrastructure provisioning with Terraform scripts",                  "Deployment"),
    ("container orchestration and scaling configuration",                   "Deployment"),

    # ── Research ──────────────────────────────────────────────────────────────
    ("researched best practices for microservices architecture design",     "Research"),
    ("investigated modern frontend frameworks for potential migration",     "Research"),
    ("analysed competitor products to create feature comparison matrix",   "Research"),
    ("explored machine learning solutions for recommendation engine",       "Research"),
    ("studied OAuth 2.0 and OpenID Connect implementation strategies",     "Research"),
    ("evaluated cloud providers pricing and performance benchmarks",        "Research"),
    ("researched GDPR compliance requirements for data handling",           "Research"),
    ("investigation into performance bottlenecks and profiling",            "Research"),
    ("analysed user behaviour data to identify pain points",               "Research"),
    ("exploring new libraries and tools for potential adoption",            "Research"),

    # ── Management ────────────────────────────────────────────────────────────
    ("reviewed team pull requests and provided detailed code feedback",    "Management"),
    ("planned sprint goals and assigned tasks to team members",            "Management"),
    ("coordinated cross-functional work between design and development",   "Management"),
    ("prepared monthly project status report for senior stakeholders",     "Management"),
    ("resource allocation planning for next quarter roadmap",              "Management"),
    ("performance review preparation and goal setting for team",           "Management"),
    ("project timeline update and risk assessment",                        "Management"),
    ("vendor evaluation and contract negotiation support",                 "Management"),
    ("team capacity planning and workload balancing",                      "Management"),
    ("coordinating release schedule across multiple teams",                "Management"),
]

# ─────────────────────────────────────────────────────────────────────────────
# Build and train pipeline at module load time (with Pure-Python Fallback)
# ─────────────────────────────────────────────────────────────────────────────
_texts = [t for t, _ in _TRAINING_DATA]
_labels = [label for _, label in _TRAINING_DATA]

_use_sklearn = False
_pipeline = None

try:
    from sklearn.feature_extraction.text import TfidfVectorizer  # type: ignore
    from sklearn.linear_model import LogisticRegression  # type: ignore
    from sklearn.pipeline import Pipeline  # type: ignore

    _pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(
            ngram_range=(1, 2),
            max_features=5000,
            sublinear_tf=True,
            stop_words='english',
        )),
        ('clf', LogisticRegression(
            max_iter=1000,
            C=5.0,
            solver='lbfgs',
        )),
    ])
    _pipeline.fit(_texts, _labels)
    _use_sklearn = True
except Exception:
    _use_sklearn = False


# ── Pure-Python TF-IDF Classifier (Fallback for C-extension restrictions) ────
class _PurePythonClassifier:
    def __init__(self, training_data):
        self.stop_words = {
            'a', 'about', 'above', 'after', 'again', 'against', 'all', 'am',
            'an', 'and', 'any', 'are', 'as', 'at', 'be', 'because', 'been',
            'before', 'being', 'below', 'between', 'both', 'but', 'by', 'can',
            'did', 'do', 'does', 'doing', 'down', 'during', 'each', 'few',
            'for', 'from', 'further', 'had', 'has', 'have', 'having', 'he',
            'her', 'here', 'hers', 'herself', 'him', 'himself', 'his', 'how',
            'i', 'if', 'in', 'into', 'is', 'it', 'its', 'itself', 'just', 'me',
            'more', 'most', 'my', 'myself', 'no', 'nor', 'not', 'now', 'of',
            'off', 'on', 'once', 'only', 'or', 'other', 'our', 'ours',
            'ourselves', 'out', 'over', 'own', 'same', 'she', 'should', 'so',
            'some', 'such', 'than', 'that', 'the', 'their', 'theirs', 'them',
            'themselves', 'then', 'there', 'these', 'they', 'this', 'those',
            'through', 'to', 'too', 'under', 'until', 'up', 'very', 'was',
            'we', 'were', 'what', 'when', 'where', 'which', 'while', 'who',
            'whom', 'why', 'will', 'with', 'you', 'your', 'yours'
        }
        self.categories = sorted(
            list(set(label for _, label in training_data))
        )
        self.doc_count = len(training_data)
        self.df = Counter()
        self.category_docs = defaultdict(list)

        for text, label in training_data:
            tokens = self._tokenize(text)
            for token in set(tokens):
                self.df[token] += 1
            self.category_docs[label].append(tokens)

        self.idf = {
            term: math.log((1 + self.doc_count) / (1 + count)) + 1.0
            for term, count in self.df.items()
        }

        self.category_vectors = {}
        for cat in self.categories:
            vec = defaultdict(float)
            for tokens in self.category_docs[cat]:
                doc_vec = self._vectorize(tokens)
                for term, val in doc_vec.items():
                    vec[term] += val
            norm = math.sqrt(sum(v * v for v in vec.values()))
            if norm > 0:
                for k in vec:
                    vec[k] /= norm
            self.category_vectors[cat] = vec

    def _tokenize(self, text):
        words = re.findall(r'\b[a-zA-Z0-9_]+\b', text.lower())
        tokens = [w for w in words if w not in self.stop_words and len(w) > 1]
        bigrams = [
            f"{tokens[i]} {tokens[i + 1]}" for i in range(len(tokens) - 1)
        ]
        return tokens + bigrams

    def _vectorize(self, tokens):
        counts = Counter(tokens)
        vec = {}
        for term, count in counts.items():
            if term in self.idf:
                tf = 1 + math.log(count)
                vec[term] = tf * self.idf[term]
        norm = math.sqrt(sum(v * v for v in vec.values()))
        if norm > 0:
            for k in vec:
                vec[k] /= norm
        return vec

    def predict(self, text):
        tokens = self._tokenize(text)
        query_vec = self._vectorize(tokens)
        if not query_vec:
            uniform = round(1.0 / len(self.categories), 4)
            return {cat: uniform for cat in self.categories}

        raw_scores = {}
        for cat, cat_vec in self.category_vectors.items():
            sim = sum(
                query_vec.get(t, 0.0) * val for t, val in cat_vec.items()
            )
            raw_scores[cat] = max(sim, 0.0)

        # Softmax with temperature
        temp = 0.25
        exp_scores = {
            cat: math.exp(score / temp) for cat, score in raw_scores.items()
        }
        total_exp = sum(exp_scores.values())
        return {cat: exp_scores[cat] / total_exp for cat in self.categories}


_pure_model = _PurePythonClassifier(_TRAINING_DATA)


# ─────────────────────────────────────────────────────────────────────────────
# Public API
# ─────────────────────────────────────────────────────────────────────────────
def predict_category(description: str) -> dict:
    """
    Given a free-text task description, return the predicted category
    and confidence score (0-1).

    Returns:
        {
            "category": str,
            "confidence": float,          # 0-1
            "confidence_pct": int,        # 0-100
            "all_scores": {cat: score}    # full probability distribution
        }
    """
    if not description or not description.strip():
        return {
            "category": "Uncategorised",
            "confidence": 0.0,
            "confidence_pct": 0,
            "all_scores": {},
        }

    text = description.strip()

    if _use_sklearn and _pipeline is not None:
        try:
            import numpy as np  # type: ignore
            proba = _pipeline.predict_proba([text])[0]
            labels = _pipeline.classes_
            scores = dict(zip(labels, proba.tolist()))

            best_idx = int(np.argmax(proba))
            best_cat = labels[best_idx]
            best_conf = float(proba[best_idx])

            return {
                "category": best_cat,
                "confidence": round(best_conf, 4),
                "confidence_pct": round(best_conf * 100),
                "all_scores": {
                    k: round(v * 100, 1) for k, v in scores.items()
                },
            }
        except Exception:
            pass

    # Pure Python fallback
    scores = _pure_model.predict(text)
    best_cat = max(scores, key=lambda k: scores[k])
    best_conf = scores[best_cat]

    return {
        "category": best_cat,
        "confidence": round(best_conf, 4),
        "confidence_pct": round(best_conf * 100),
        "all_scores": {
            k: round(v * 100, 1) for k, v in scores.items()
        },
    }
