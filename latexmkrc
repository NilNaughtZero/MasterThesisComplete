$latex = 'platex -interaction=nonstopmode -file-line-error -synctex=1';
# Use an absolute path to the pbibtex wrapper so latexmk's internal chdir
# doesn't make a relative path invalid. Compute project root at rc-eval time.
use Cwd;
$PROJECT_ROOT = Cwd::abs_path('.');
$bibtex = "sh '$PROJECT_ROOT/scripts/pbibtex_wrapper.sh' %B";
$dvipdf = 'dvipdfmx -v %O -o %D %S';
$makeindex = 'mendex %O -o %D %S';
$pdf_mode = 3; 
$out_dir = 'out';
$ENV{TZ} = 'Asia/Tokyo';
# Prefer Homebrew Ghostscript early in PATH for post-processing tools (if used).
$ENV{PATH} = '/usr/local/Cellar/ghostscript/10.05.1/bin:' . $ENV{PATH};
# Note: Overriding OPENTYPEFONTS/TTFONTS on macOS can lead dvipdfmx to resolve
# fonts in unexpected locations and produce PDFs that rely on system fonts.
# This degrades PDF.js compatibility（日本語が内蔵ビューアで消える等）.
# そのため、これらの環境変数の強制指定は無効化します。
# $ENV{OPENTYPEFONTS} = '/usr/share/fonts//:';
# $ENV{TTFONTS} = '/usr/share/fonts//:';

# macOS: use Skim for previewing (reliable auto-reload & SyncTeX handling)
# If Skim is installed, enable continuous preview updates. Otherwise fall back to Preview.app.
if ($^O =~ /darwin/i) {
  if (-e "/Applications/Skim.app") {
    $pdf_previewer = 'open -a Skim';
    # Enable continuous preview mode in latexmk
    $make_preview_continuous = 1;
    # Try to update the existing preview window instead of reopening it
    $pdf_update_method = 1;
  } else {
    # macOS Preview may lock files and is less reliable for continuous updates
    $pdf_previewer = 'open -a Preview';
    $make_preview_continuous = 0;
  }
}