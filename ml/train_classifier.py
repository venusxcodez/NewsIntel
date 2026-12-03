import os
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report, confusion_matrix
import joblib

def main():
    print("--- Step 2: Load and validate the dataset ---")
    dataset_path = '../newsintel_naive_bayes_dataset.csv'
    
    if not os.path.exists(dataset_path):
        print(f"Error: Dataset not found at {dataset_path}")
        return

    df = pd.read_csv(dataset_path)
    
    # Validation
    total_records = len(df)
    missing_values = df.isnull().sum().to_dict()
    duplicates = df.duplicated().sum()
    
    print(f"Total records: {total_records}")
    print(f"Missing values:\n{df.isnull().sum()}")
    print(f"Duplicate records: {duplicates}")
    
    if 'category' in df.columns:
        print("\nRecords per category:")
        print(df['category'].value_counts())
    else:
        print("Error: 'category' column missing!")
        return
        
    expected_cols = {'title', 'article', 'category'}
    if not expected_cols.issubset(set(df.columns)):
        print(f"Error: Missing columns. Found: {df.columns.tolist()}")
        return
        
    # Drop rows with missing text or category just in case
    df = df.dropna(subset=['title', 'article', 'category'])
    
    print("\n--- Step 3: Prepare classification text ---")
    # Using simple combination of title and article. TF-IDF handles the tokenization and lowercasing.
    df['classification_text'] = df['title'] + " " + df['article']
    
    X = df['classification_text']
    y = df['category']
    
    print("\n--- Step 4: Train/test split ---")
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    print(f"Training set size: {len(X_train)}")
    print(f"Testing set size: {len(X_test)}")
    
    print("\n--- Step 5: TF-IDF Vectorization ---")
    # Using standard parameters: lowercasing, stopping common english words, limiting features to 10k to prevent explosion
    vectorizer = TfidfVectorizer(stop_words='english', max_features=10000)
    
    # Fit only on training
    X_train_tfidf = vectorizer.fit_transform(X_train)
    X_test_tfidf = vectorizer.transform(X_test)
    print(f"TF-IDF Vocabulary size: {len(vectorizer.vocabulary_)}")
    
    print("\n--- Step 6: Train Multinomial Naive Bayes ---")
    clf = MultinomialNB()
    clf.fit(X_train_tfidf, y_train)
    print("Model training complete.")
    
    print("\n--- Step 7: Evaluate the model ---")
    y_pred = clf.predict(X_test_tfidf)
    
    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred, average='weighted')
    rec = recall_score(y_test, y_pred, average='weighted')
    f1 = f1_score(y_test, y_pred, average='weighted')
    
    print(f"Accuracy:  {acc:.4f}")
    print(f"Precision: {prec:.4f}")
    print(f"Recall:    {rec:.4f}")
    print(f"F1-score:  {f1:.4f}")
    
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))
    
    print("Confusion Matrix:")
    print(confusion_matrix(y_test, y_pred))
    
    print("\n--- Step 8: Save the trained artifacts ---")
    model_path = 'news_classifier.pkl'
    vectorizer_path = 'tfidf_vectorizer.pkl'
    joblib.dump(clf, model_path)
    joblib.dump(vectorizer, vectorizer_path)
    print(f"Saved model to {model_path}")
    print(f"Saved vectorizer to {vectorizer_path}")
    
    print("\n--- Step 9 & 10: Standalone prediction test ---")
    def predict_category(title, article):
        text = title + " " + article
        text_tfidf = vectorizer.transform([text])
        pred_cat = clf.predict(text_tfidf)[0]
        
        # Get probability
        proba = clf.predict_proba(text_tfidf)[0]
        class_idx = list(clf.classes_).index(pred_cat)
        confidence = proba[class_idx]
        
        return pred_cat, confidence

    # Run manual tests
    test_cases = [
        {
            "title": "Apple Announces New Artificial Intelligence Features",
            "article": "Apple introduced new AI capabilities for its devices, aiming to compete with Microsoft and Google in the generative AI race."
        },
        {
            "title": "Federal Reserve Cuts Interest Rates Again",
            "article": "The central bank decided to lower interest rates by 25 basis points as inflation cools down and the labor market shows signs of softening."
        },
        {
            "title": "Real Madrid Wins Champions League Final",
            "article": "In a thrilling match against Borussia Dortmund, Real Madrid secured their 15th European title with two late goals."
        },
        {
            "title": "Taylor Swift Announces New Album Release Date",
            "article": "The pop superstar revealed that her highly anticipated upcoming album will drop next month, featuring collaborations with several notable artists."
        },
        {
            "title": "NASA Rover Discovers Signs of Ancient Water on Mars",
            "article": "The Perseverance rover has found compelling evidence of ancient riverbeds, suggesting the red planet may have once harbored microbial life."
        },
        {
            "title": "UN Summit Addresses Global Climate Crisis",
            "article": "World leaders gathered in Geneva to negotiate a new international treaty aimed at significantly reducing carbon emissions over the next decade."
        }
    ]
    
    for i, tc in enumerate(test_cases, 1):
        cat, conf = predict_category(tc['title'], tc['article'])
        print(f"Test {i}:")
        print(f"  Title: {tc['title']}")
        print(f"  Predicted Category: {cat}")
        print(f"  Confidence: {conf:.4f}\n")

if __name__ == "__main__":
    main()
