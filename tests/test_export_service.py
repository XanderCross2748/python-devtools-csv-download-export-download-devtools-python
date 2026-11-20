from src.export_service import BuildEvent, Diagnostic, ReleaseOperation, render_csv


def test_error_diagnostic_marks_build_for_review_and_keeps_release_row():
    payload = render_csv(
        [BuildEvent("b1", "abc123", "failed")],
        [ReleaseOperation("r1", "production", "completed")],
        [Diagnostic("b1", "error", "unit tests failed")],
    ).decode()
    assert "build,b1,needs_review,abc123,unit tests failed" in payload
    assert "release,r1,completed,production," in payload

