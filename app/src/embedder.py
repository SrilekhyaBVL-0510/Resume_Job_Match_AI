from sentence_transformers import SentenceTransformer

model = SentenceTransformer('all-MiniLM-L6-v2')

def get_embedding(text):
    # converts a single text into a embedding vector
    return model.encode(text)


def get_embeddings(text_list):
    # converts a list of texts into a list of embedding vectors
    return model.encode(text_list)
