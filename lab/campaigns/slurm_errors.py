"""Typed Slurm lifecycle failures shared across controller adapters."""


class SubmissionAcknowledgementLost(RuntimeError):
    """Slurm may have accepted the job but its job-ID response was lost."""


class SlurmJobNotFound(RuntimeError):
    """The requested job has aged out of scontrol's active job records."""
