# gedcom-ancestor-ethnicity
Convert a genealogy gedcom file into a display of ancestor
ethnicities based on the birth location of ancestors.
Each person gets a list of ethniclty percentages.

## Display ##

Output file in DOT format can be viewed via 
- GraphViz: https://graphviz.org

## Options ##

--version

Display version number then exit.

--debug

Putput to stderr, messages about the path of the ancestry determination. 

--reverse

In dot format output, reverse the direction of the parent to child links in order to
flip the orientation of the whole graph.

--thick

Increase the size of the connecting lines in DOT format output. Can be included multiple times for extra thickness.

--personid= <id value>
  
The id of the person to select for output. Used in combination with the iditem option.
By default this is the the individual xref in the gedcom file and so may be given as for example
as @i42@ or I42 or just 42.

The person selection is required.

--iditem=  XREF, REFN or user specified such as EXID, REFNUM, etc.
  
The tag in the gedcom file used to match the specified person. Default is xref which is the gedcom individual identifier.
  When using a non-xref tag, the given personid value must match exactly the value in the gedcom file. The match makes
  use of the readgedcom function find_individuals so an id name such as birth.date may be used or for a custom event such as
  event.extraref If more than one match is found the first (unordered) one is taken.

--names 

Include names in the display. Disabled by default for annonimity.
  
--dates
  
Include birth and death years in the display. Disabled by default for annonimity.

--places

Include birth places in the display. Disabled by default for annonimity.

--genders

Include gender in the display. isabled by default for annonimity.

--keepcountry

Prevent the special case country names swapping. Currently, "Syria"
changes to "Lebanon".

--libpath=directory-containing-readgedcom

Location containing the readgedcom.py library file. The path is relative to the program being used. An absolute path will not work. Default is the same location as the program (".").

## Usage ##

Minimal usage.
```
gedcom-ancestor-ethnicity.py --person 6 gedcom-filename > out.dot
graphviz -Tpng out.dot -o tree.png
```

## Output Formats ##

DOT: https://graphviz.org/doc/info/lang.html

## Installation ##

- Requires python 3.6+
- Copy Python file and supporting style file(s).
- also requires gedcom library [readgedcom.py](https://github.com/johnandrea/readgedcom)

## Limitations ##
  
- Input GEDCOM file sould be will formed
- Might not escape all non-Latin characters
  
## Future ##

- Don't let percentges get less than 1
- Check for loops
- Colour country names
- Handle more country swaps, i.e. "England, UK" to "England"
- Limit the number of generations to use or display.
