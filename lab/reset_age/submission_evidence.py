"""Complete EXP112 evidence uses the same lifecycle, with method-specific science."""
from .submission_prerequisite import CODE as DEVELOPMENT_CODE

CODE = DEVELOPMENT_CODE.replace("Contract('mixed-development')", "Contract('submission-comparison')").replace(
    "age_stage='mixed-development'", "age_stage='submission-comparison'").replace(
    'from lab.reset_age.observations import verify_screen,compare_pair',
    'from lab.reset_age.observations import verify_screen\nfrom lab.reset_age.submission_validation import compare_pair').replace(
    " assert verify_screen(row,q,original)==row['screen_audit']['validation']",
    " if method=='rank4_mixed_age':assert verify_screen(row,q,original)==row['screen_audit']['validation']")

CODE = CODE.replace(
    ' checked=validate(row,probe,source',
    " if method=='rank4_mixed_age':\n  from lab.reset_age.submission_package import verify_run_package\n  assert verify_run_package(row,q)==row['submission_package']['validation']\n checked=validate(row,probe,source")
