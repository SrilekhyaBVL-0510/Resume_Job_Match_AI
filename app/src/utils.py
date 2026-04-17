def print_ranked_results(results):
    """
    Prints resume ranking results in a clean table format.
    """

    print("\n📌 Resume Ranking Results:\n")
    print(f"{'Rank':<6}{'Resume Name':<20}{'Match Score'}")
    print("-" * 40)

    for result in results:
        print(f"{result['rank']:<6}{result['resume_name']:<20}{result['match_score']}%")


def get_top_resume(results):
    """
    Returns the best matching resume.
    """

    if not results:
        return None

    return results[0]