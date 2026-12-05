# Resolve the old command lines without leaving generated files in the repository root.
for (@ARGV) {
    s{^(?:\.[\\/])?(resume_ats(?:_static)?(?:\.tex)?)$}{careerkit/templates/$1};
}
@default_files = ("careerkit/templates/resume_ats.tex", "careerkit/templates/resume_ats_static.tex");
my $resume_target = grep { m{(?:^|[\\/])resume_ats(?:_static)?(?:\.tex)?$} } @ARGV;
my $default_target = !@ARGV || ((grep { $_ eq "-pdf" } @ARGV) && !(grep { !/^-/ } @ARGV));
if (-f "career.py" && ($resume_target || $default_target)) {
    $out_dir = "build/latexmk";
    my $python = -f ".venv/Scripts/python.exe" ? ".venv/Scripts/python.exe"
               : -f ".venv/bin/python" ? ".venv/bin/python" : "python";
    system($python, "career.py", "prepare-tex") == 0 or die "Career data generation failed\n";
}
