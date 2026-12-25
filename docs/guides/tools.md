# Tools: try, save, check, publish, go back

In Git Bash, from the Highrise folder. One Unreal at a time; close your own editor first, because it locks files and saving over them fails without an error. Test pictures, records and the log (`ue.log`) go to `%LOCALAPPDATA%/Temp/highrise`.

A version is named by one word: `now` (the current apartment), a number (a draft, or that number in History), or a full `/Game/...` name.

| Step | Command |
| --- | --- |
| Run any script | `bash Source/Tools/unreal/ue.sh C:/full/path/script.py "-Args" now` |
| Run a unit or city script | `bash Source/Units/shared/run.sh L12 script.py "-Args" now`, `bash Source/City/run.sh now script.py "-Args"` |
| Save a draft | `-From=now -As=109` makes `/Game/Drafts/v109`. The current apartment is never saved over |
| Quick check | `bash Source/Tools/pictures/check.sh 109`: five pictures of U02 against the approved ones. It waits until the brightness has settled, so the size of the editor window no longer matters |
| Speed | `bash Source/Tools/measure/perf.sh now tag "600 -120 3206 -5 200"`. Look at `GPUTime`: below 16.7 ms is 60 a second. The living room takes about 9.4 |
| What differs between two versions | `Source/Tools/measure/diff_maps.py "-From=110 -As=now"` |
| **Publish, after the checks pass** | `ue.sh .../Source/Tools/unreal/publish.py "-Draft=109 -Name=new_sofa" now` |
| Compile the C++ code for the editor | `bash Source/Tools/unreal/compile.sh`, a few seconds, Unreal closed |
| Ride units through all their floors and check the windows | `ue.sh .../Source/Units/windows/ride.py "-Units=L09,U02" now` ([more](units.md#windows-per-floor)) |
| Visit a home in Play and check it | `ue.sh .../Source/Units/layouts/visit.py "-Home=4704 -Doors=1 -Walk=1" now` ([more](units.md#a-new-home-from-a-plan-file)) |
| Make the app | `bash Source/Tools/app/package.sh Shipping`, about a minute, into `Documents/Highrise App`. `Development` makes a test copy in the temporary folder, which `app/try.sh name` photographs, `try.sh name speed` measures and `try.sh name light` checks against Play (after `app/light.sh`). Also builds the compiled code for the editor. The plan |
| New approved pictures | `check.sh now base` |

Publishing copies the current apartment to `/Game/History/v<number>_<date>_<name>` and makes the draft the current one. Then: delete the draft, keep at most six in History, update [START-HERE](../../README.md), and make a backup.

**To go back:** publish works the other way round too. Open the version in `/Game/History` to look at it; to make it current again, save it as a new draft and publish that.

## Which checks
Small fix: a picture of the fix and the quick check. Furniture or a larger stage: also `fit.py` and one speed reading. Everything (walking, doors, Color, Plain, Hide) only at the end of a large piece of work. Say what was skipped.

## Reading the checks
- Below about 1.5 difference is normal. Look at the pictures before judging a number.
- Pictures taken too soon come out dark, because the eye is still adjusting. Use `-Hold=9`, and run old and new back to back.
- Judge mirrors only in the player's view (`pictures/player.py`).
- Empty the output folder first: Unreal adds a number instead of replacing a picture.
- `perf.sh` does not run the weather script, so its clouds are not in the number.
- Record names: letters and digits only.

## If the Highrise folder moves
Run `python Source/Tools/set_address.py`: it writes the new address into every script. Scripts in the archive are not updated.

## Read-only
`C:/Claude/Blender` and `C:/Claude/Unreal/Apartment`.
