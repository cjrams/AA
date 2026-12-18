# A class framework for Computational Astronomy [![Build Status](https://travis-ci.org/cjrams/AA.svg?branch=master)](https://travis-ci.org/cjrams/AA)

This is a GitHub clone from the project made by PJ Naughter at http://www.naughter.com/aa.html

**Archive notice:** [AA+ 2.75](https://github.com/cjrams/AA/tree/2.75) is the
final release mirrored here. For newer releases, download the official ZIP from
[PJ Naughter's AA+ page](http://www.naughter.com/aa.html) and use the
[local updater](#update-aa-locally) in your checkout.

Copyright (Extracted form  PJ Naughter page)
* You are allowed to include the source code in any product (commercial, shareware, freeware or otherwise) when your product is released in binary form.
* You are allowed to modify the source code in any way you want except you cannot modify the copyright details at the top of each module.
* If you want to distribute source code with your application, then you are only allowed to distribute versions released by the author. This is to maintain a single distribution point for the source code.

## Update AA+ locally

From the repository root, run `python3 update_aaplus.py` to preview changes
from the official AA+ release ZIP. Add `--apply` to replace `aaplus/`, including
removing files no longer shipped upstream. The script refuses to replace
`aaplus/` if it contains local changes, including untracked or ignored files.
It leaves the top-level build and packaging files alone and does not stage or
commit anything.

If upstream's HTTPS certificate cannot be verified, preview a trusted local
copy of the ZIP with `python3 update_aaplus.py --archive /path/to/aaplus.zip`.
To explicitly accept an unauthenticated HTTP download instead:

```sh
python3 update_aaplus.py --allow-http
python3 update_aaplus.py --allow-http --apply
```

The updater requires Python 3 and Git, plus curl for downloads. Review the
result with `git status` and check the source distribution terms above before
publishing any update.
