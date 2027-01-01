# gedcom-ancestor-ethnicity
Convert a genealogy gedcom file into a display of ethnicities based on the nationality fact or birth location of ancestors. The nationality fact takes preference over the birth country. Each person gets a list of ethnicity percentages and generation count from the start person.

At the very least, this will help locate people who's settings need to be reviewed.

For the countries, it helps if everyone to be examined has properly geocoded places of birth, such as "Lincoln, Lincolnshire, England, UK", "Paris, France", etc. or at least they are consistently named. Without nationality facts, country only becomes a problem reaching back through history when country names changed or were not used. The result might be similar to HRH QEII (see examples).

## Display ##

Output file on standard out in DOT format can be viewed via 
- GraphViz: https://graphviz.org

## Options ##

--version

Display version number then exit.

--debug

Output to stderr, messages about the path of the ethnicity determination. 

--colours

Give each country a colour for easier visual tracking.

--reverse

In dot format output, reverse the direction of the parent to child links in order to flip the orientation of the whole graph.

--thick

Increase the size of the connecting lines in DOT format output. Can be included multiple times for extra thickness.

--personid= value
  
The id of the person to select for output. Used in combination with the iditem option.
By default this is the the individual xref in the gedcom file and so may be given as for example
as @i42@ or I42 or just 42.

The person selection is required.

--iditem= XREF, REFN or user specified such as EXID, REFNUM, etc.
  
The tag in the gedcom file used to match the specified person. Default is xref which is the gedcom individual identifier.
  When using a non-xref tag, the given personid value must match exactly the value in the gedcom file. The match makes
  use of the readgedcom function find_individuals.

--names 

Include names in the display. Disabled by default for anonymity.
  
--dates
  
Include birth and death years in the display. Disabled by default for anonymity.

--places

Include birth places in the display. Disabled by default for anonymity.

--genders

Include gender in the display. Disabled by default for anonymity.

--newworld

Allow birth countries in the new world to be used as sources for ethnicity. Disabled by default.
First peoples could use specific nationality values rather than birth country.
Currently includes Canada, United States, Australia, and New Zealand.

--keepcountry

Prevent the special case country names swapping. Currently: "Syria" changes to "Lebanon"; which might not be correct for everyone.

--libpath=directory-containing-readgedcom

Location containing the readgedcom.py library file. The path is relative to the program being used. An absolute path will not work. Default is the same location as the program (".").

## Usage ##

Minimal usage
```
gedcom-ancestor-ethnicity.py --person 6 gedcom-filename > out.dot
graphviz -Tpng out.dot -o tree.png
```
Graphviz can output to several formats via "-T" gif, jpeg, pdf, svg, etc.

## Output Formats ##

DOT: https://graphviz.org/doc/info/lang.html

## Installation ##

- Requires python 3.6+
- Copy Python file to your computer
- Also requires gedcom library [readgedcom.py](https://github.com/johnandrea/readgedcom). Which can just be downloaded and placed alongside this script.
  
## Limitations ##
  
- Input GEDCOM file should be well formed
- Might not escape all non-Latin characters
- See the discussion above on place names
  
## Future ##

- Customize the country name swapping with a user supplied list
- Limit the number of generations to examine or to display.
