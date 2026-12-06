
def generate_explanation(
    source_title,
    recommended_title,
    terms
):
    if not terms:
        return (
            f"Une proximité textuelle a été détectée entre "
            f"{source_title} et {recommended_title}."
        )

    terms_text = ", ".join(terms)

    return (
        f"Le résumé de « {recommended_title} » partage "
        f"plusieurs éléments avec « {source_title} », "
        f"notamment : {terms_text}. "
        f"Ces termes contribuent à la proximité textuelle "
        f"entre les deux ouvrages."
    )
