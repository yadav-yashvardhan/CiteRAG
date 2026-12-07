import time
import requests

API_URL = "http://127.0.0.1:8000/ask"
DOCUMENT_ID = 3  # Apni uploaded PDF ka exact document_id yahan daalo

# Apni PDF ke hisaab se 6-10 sawaal yahan likho (kuch andar se, kuch bahar se)
TEST_CASES = [
    {"question": "What is the main topic of this document?", "expected_in_doc": True},
    {"question": "List the key rules or points mentioned in the file.", "expected_in_doc": True},
    {"question": "Who won the 2011 Cricket World Cup?", "expected_in_doc": False},
    {"question": "What is the recipe for butter chicken?", "expected_in_doc": False},
]

def run_benchmark():
    total = len(TEST_CASES)
    passed = 0
    latencies = []

    print(f"Running CiteRAG Evaluation on Document ID: {DOCUMENT_ID}...\n")

    for i, test in enumerate(TEST_CASES, 1):
        start_time = time.time()
        res = requests.post(API_URL, json={
            "document_id": DOCUMENT_ID,
            "question": test["question"]
        }).json()
        elapsed = round(time.time() - start_time, 2)
        latencies.append(elapsed)

        answer = res.get("answer", "")
        is_rejected = "Not found in the uploaded document" in answer

        # Check karo kya system ne sahi decision liya
        success = (not is_rejected) if test["expected_in_doc"] else is_rejected
        if success:
            passed += 1

        status = "PASS" if success else "FAIL"
        print(f"[{status}] Q{i}: {test['question']}")
        print(f"       Confidence: {res.get('confidence')} | Latency: {elapsed}s | Answer: {answer[:80]}...\n")

    accuracy = round((passed / total) * 100, 1)
    avg_latency = round(sum(latencies) / total, 2)

    print("=" * 50)
    print(f"Evaluation Summary: {passed}/{total} Passed ({accuracy}% Accuracy)")
    print(f"Average Query Latency: {avg_latency} seconds")
    print("=" * 50)

if __name__ == "__main__":
    run_benchmark()