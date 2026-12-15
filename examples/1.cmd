rem william
..\gedcom-ancestor-ethnicity.py --personid=17 --places --names small-royals-2021.ged >1.dot 2>1.err

"c:\Program files\Graphviz\bin\dot.exe" -Tpng 1.dot -o 1.png
