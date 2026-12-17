rem 0 should be no problems
..\gedcom-ancestor-ethnicity.py --personid=1 --names --places --colour test-families.ged >test-families.dot 2>test-families.err
"c:\Program files\Graphviz\bin\dot.exe" -Tpng test-families.dot -o test-families.png 2>>test-families.err

rem 1 should give an error
..\gedcom-ancestor-ethnicity.py --personid=1 --names --places --colour own-grandfather.ged >own-grandfather.dot 2>own-grandfather.err
"c:\Program files\Graphviz\bin\dot.exe" -Tpng own-grandfather.dot -o own-grandfather.png 2>>own-grandfather.err

rem 2 should not be an error even thow the same person shows up twice
..\gedcom-ancestor-ethnicity.py --personid=1 --names --places --colour wifes-grandfather.ged >wifes-grandfather.dot 2>wifes-grandfather.err
"c:\Program files\Graphviz\bin\dot.exe" -Tpng wifes-grandfather.dot -o wifes-grandfather.png 2>>wifes-grandfather.err

