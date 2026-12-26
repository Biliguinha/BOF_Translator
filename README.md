# Breath of Fire Text Editor
Extractor and markup intermediary for editing text sections found in Breath of Fire III and IV.

## Installing
The current grammar, to put it nicely, sucks, and requires the Earley parser (worst case complexity of O(n³)) to run. To mitigate this, you might want to use a faster implementation of Python, such as PyPy.

### Using CPython
1. Download the latest [Python](https://www.python.org/downloads/) version
2. When installing Python, make sure that "Add Python 3.xx" is ticked
3. Open a command prompt window
4. Type `python -m pip install git+https://github.com/Biliguinha/BOF_Translator`

### Using PyPy
1. Download the latest [PyPy](https://pypy.org/download.html) version
2. Extract the contents of the .zip
3. Copy the address of this directory
4. Open a command prompt window
5. Type `[dir]/pypy.exe -m pip install git+https://github.com/Biliguinha/BOF_Translator` replacing [dir] with the path to the the PyPy folder

## Usage
All commands require specifying the mode with `-m` (`3`, `4`, or `5`) and an output file with `-o`.

### Extractor
To extract text from an `.EMI` file into a markup `.txt` file:
Example: python init.py extract -m 4 FIRST.EMI -o FIRST.txt

### Editor (Injector)
For normal injection (modes `3` and `4`):
Example: python init.py -m 3 edit INPUT.txt -o OUTPUT.EMI

```
bof-text edit FILENAME [-c]
```
The argument `-c` is an optional flag that tells the editor to perform the patch on a copy instead of the original file.

To create a new binary file, run:
```
bof-text edit FILENAME -n

```
## Special Cases (Manual Mode Selection)

Both `AB000_00.EMI` and `INIT.EMI` contain two different signatures, each requiring a specific mode and command:

### `AB000_00.EMI`
* `00 00 01 80` → mode `5` (`edit2`)
* `00 70 01 80` → mode `4` (`edit`)

### `INIT.EMI`
* `00 70 01 80` → mode `4` (`edit`)
* `00 18 02 80` → mode `5` (`edit2`)


## Syntax
For information about the syntax of the intermediary markup, see [SYNTAX.MD](SYNTAX.MD)
