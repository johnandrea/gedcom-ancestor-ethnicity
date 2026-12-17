del r.err
del 1.dot
del 1-colour.dot
del 1.png
del 1-colour.png

rem william
..\gedcom-ancestor-ethnicity.py --personid=17 --names small-royals-2021.ged >1.dot 2>r.err
"c:\Program files\Graphviz\bin\dot.exe" -Tpng 1.dot -o 1.png 2>>r.err

..\gedcom-ancestor-ethnicity.py --personid=17 --names --colours small-royals-2021.ged >1-colour.dot 2>>r.err
"c:\Program files\Graphviz\bin\dot.exe" -Tpng 1-colour.dot -o 1-colour.png 2>>r.err

rem george v
rem ..\gedcom-ancestor-ethnicity.py --personid=77 --names  small-royals-2021.ged >out.dot 2>r.err

rem george v, lots of percentages
rem ..\gedcom-ancestor-ethnicity.py --personid=77 --names large-royals-2023.ged >out.dot 2>r.err


rem "c:\Program files\Graphviz\bin\dot.exe" -Tpng out.dot -o tree.png

rem erase empty error file
rem forfiles /m *.err /c "cmd /c if @fsize==0 del @file"