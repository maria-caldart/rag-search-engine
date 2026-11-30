import argparse
from lib.search_utils import load_dataset
from lib.keyword_search import InvertedIndex, load_command, find_title_by_query, print_results
from lib.keyword_search import build_command, preprocess_one_term, bm25_idf_command, bm25_tf_command
import hyperparameters as hp

def main() -> None:
    parser = argparse.ArgumentParser(description="Keyword Search CLI")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    search_parser = subparsers.add_parser("search", help="Search movies using keywords")
    search_parser.add_argument("query", type=str, help="Search query")
    
    build_parser = subparsers.add_parser("build", help="Build the inverted index")
    
    tf_parser = subparsers.add_parser("tf", help="Return the term frecuency for a given term and document")
    tf_parser.add_argument("doc_id", type=str, help="Document from which to check term frecuency")
    tf_parser.add_argument("term", type=str, help="Term to search for in document")

    idf_parser = subparsers.add_parser("idf", help="Return the idf for a given term")
    idf_parser.add_argument("term", type=str, help="Term to search for in collection")

    tf_idf_parser = subparsers.add_parser("tfidf", help="Return the tf-idf for a given term in a document")
    tf_idf_parser.add_argument("doc_id", type=str, help="Document from which to check tf-idf")
    tf_idf_parser.add_argument("term", type=str, help="Term to search for in document")

    bm25_idf_parser = subparsers.add_parser(
        "bm25idf", help="Get BM25 IDF score for a given term"
    )
    bm25_idf_parser.add_argument("term", type=str, help="Term to get BM25 IDF score for")

    bm25_tf_parser = subparsers.add_parser(
        "bm25tf", help="Get BM25 TF score for a given document ID and term"
    )
    bm25_tf_parser.add_argument("doc_id", type=int, help="Document ID")
    bm25_tf_parser.add_argument("term", type=str, help="Term to get BM25 TF score for")
    bm25_tf_parser.add_argument(
        "k1", type=float, nargs="?", default=hp.BM25_K1, help="Tunable BM25 K1 parameter"
    )
    
    args = parser.parse_args()
    movies = InvertedIndex()

    match args.command:
        case "search":
            query = args.query
            print("Searching for: " + query)
            load_command(movies)
            results = find_title_by_query(movies, query)
            print_results(results)
            pass
        case "build":
            build_command(movies)
        case "tf":
            doc_id = int(args.doc_id)
            term = args.term
            load_command(movies)
            new_term = preprocess_one_term(term)
            tf = movies.get_tf(doc_id, new_term)
            print(tf)
        case "idf":
            term = args.term
            load_command(movies)
            new_term = preprocess_one_term(term)
            idf = movies.get_idf()
            print(f"Inverse document frequency of '{args.term}': {idf:.2f}")
        case "tfidf":
            doc_id = int(args.doc_id)
            term = preprocess_one_term(args.term)
            load_command(movies)
            tf = movies.get_tf(doc_id, term)
            idf = movies.get_idf(term)
            tf_idf = tf*idf
            print(f"TF-IDF score of '{args.term}' in document '{args.doc_id}': {tf_idf:.2f}")
        case "bm25idf":
            term = args.term
            bm25_idf = bm25_idf_command(term)
            print(f"BM25 IDF score of '{args.term}': {bm25_idf:.2f}")
        case "bm25tf":
            doc_id = int(args.doc_id)
            term = args.term
            k1 = args.k1
            bm25_tf = bm25_tf_command(doc_id, term, k1)
            print(f"BM25 TF score of '{args.term}' in document '{args.doc_id}': {bm25_tf:.2f}")
        case _:
            parser.print_help()


if __name__ == "__main__":
    main()
