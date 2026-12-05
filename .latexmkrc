# Preserve the two historic root entry points. Generated bundles compile with -norc.
if (-f "career.py" && grep { /(?:^|[\\\/])resume_ats(?:_static)?(?:\.tex)?$/ } @ARGV) {
    my $python = -f ".venv/Scripts/python.exe" ? ".venv/Scripts/python.exe"
               : -f ".venv/bin/python" ? ".venv/bin/python" : "python";
    system($python, "career.py", "prepare-tex") == 0 or die "Career data generation failed\n";
}
