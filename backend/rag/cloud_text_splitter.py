
from langchain_text_splitters import (
    RecursiveCharacterTextSplitter
)

from functools import lru_cache

from tokenizers import Tokenizer

from backend.config import config


@lru_cache(maxsize=1)
def get_tokenizer():

    return Tokenizer.from_pretrained(
        config.CLOUD_EMBEDDING_MODEL
    )


def token_length(text):

    return len(
        get_tokenizer().encode(
            text,
            add_special_tokens=False
        ).ids
    )


def split_cloud_documents(documents):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=200,
        chunk_overlap=40,
        length_function=token_length
    )

    return splitter.split_documents(documents)
