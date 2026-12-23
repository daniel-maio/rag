import pandas as pd

def metric_mrr(retrieved_docs, query):
    """MRR (Mean Reciprocal Rank)"""

    ground_truth = pd.read_csv("../app/scripts/ground_truth/dataset.csv")

    expected_id = ground_truth.loc[ground_truth["question"] == query, 'document'].item()

    for rank, doc in enumerate(retrieved_docs, start=1):
        if doc["doc_id"] == expected_id:
            mrr = (1 / rank)
            rank = rank-1
            
            return mrr, rank

    else:
        return 0.0, 0.0