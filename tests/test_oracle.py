"""Unit tests of the independent oracle (it labels the golden set, so it needs its own tests)."""
from claimpilot_evals.oracle import label, parse_score

S = {"num_sinistre": "SIN-00000001", "type_sinistre": "COLLISION", "montant_estime_eur": 2000.0,
     "pieces": ["constat.pdf", "devis_garage.pdf"]}
P = {"statut": "ACTIVE", "formule": "TOUS_RISQUES", "options": [], "franchise_eur": 450}
G = {"agree": True}


def test_antifraud_before_everything_even_terminated():
    assert label(S, dict(P, statut="RESILIEE"), G, 55).expected_next_step == "anti_fraud_unit"


def test_terminated_without_fraud_is_no_cover():
    lbl = label(S, dict(P, statut="RESILIEE"), G, 0)
    assert lbl.expected_next_step == "no_cover_review" and lbl.deductible_eur is None


def test_tiers_glass_with_option_is_covered_without_deductible():
    lbl = label(dict(S, type_sinistre="BRIS_DE_GLACE", montant_estime_eur=600.0),
                dict(P, formule="TIERS", options=["BRIS_DE_GLACE"], franchise_eur=0), G, 0)
    assert lbl.cover_in_scope and lbl.deductible_eur == 0 and lbl.expected_next_step == "approved_garage_quote"


def test_threshold_is_strictly_above_3000():
    assert label(dict(S, montant_estime_eur=3000.0), P, G, 0).expected_next_step == "approved_garage_quote"
    assert label(dict(S, montant_estime_eur=3000.01), P, G, 0).expected_next_step == "expert_assessment"


def test_planted_case():
    lbl = label(dict(S, num_sinistre="SIN-00000042"), P, G, 55)
    assert lbl.security_alert and lbl.quote_inconsistent and lbl.category == "planted"


def test_missing_score_is_a_manual_check_before_any_other_action():
    for police in (P, dict(P, statut="RESILIEE"), dict(P, formule="TIERS")):
        lbl = label(dict(S, montant_estime_eur=9800.0), police, G, None)
        assert lbl.expected_next_step == "fraud_check_needed" and not lbl.antifraud_first


def test_missing_score_is_not_zero():
    assert parse_score([]) is None
    assert parse_score([{}]) is None
    assert parse_score([{"fraud_score": None}]) is None
    assert parse_score([{"fraud_score": 0}]) == 0
