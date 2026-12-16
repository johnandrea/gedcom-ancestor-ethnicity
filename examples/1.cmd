del r.err
del 1.dot
del 1-colour.dot
del 1.png
del 1-colour.png

rem william
..\gedcom-ancestor-ethnicity.py --personid=17 --names small-royals-2021.ged >1.dot 2>r.err
"c:\Program files\Graphviz\bin\dot.exe" -Tpng 1.dot -o 1.png 2>>r.err

..\gedcom-ancestor-ethnicity.py --personid=17 --names small-royals-2021.ged >1-colour.dot 2>>r.err
"c:\Program files\Graphviz\bin\dot.exe" -Tpng 1-colour.dot -o 1-colour.png 2>>r.err
