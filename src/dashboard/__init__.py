"""Phase 06 — demonstration dashboard (Streamlit) built on the Phase 05 main model.

The dashboard never trains anything. `export` turns the v2 / week 4 logistic regression into a
small, dependency-free JSON model plus a scored test cohort; `model` re-implements the
prediction in numpy (verified against the sklearn pipeline in the tests) so the app runs from a
clean clone, without the OULAD download and without unpickling sklearn objects.
"""
