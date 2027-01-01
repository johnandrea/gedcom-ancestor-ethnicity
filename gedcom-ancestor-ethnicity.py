#!/usr/bin/python3

"""
Convert a genealogy gedcom file into a display of ancestor
ethnicities based on the nationality fact or birth location of ancestors.
Each person gets a list of ethniclty percentages and generation count from the start person.

This code is released under the MIT License: https://opensource.org/licenses/MIT
Copyright (c) 2026 John A. Andrea

No support provided.
"""

import sys
import argparse
import importlib.util
import os

# globals that will be modified

i_colour = -1
country_colour = dict()

# info about ancestors
ancestors = dict()

# "new world" countries that won't count as ethnicity
newworld_places = ["Canada", "United States", "USA", "Australia", "New Zealand"]


def get_version():
    return '1.9.5'


def country_swap( s ):
    if s == 'Syria':
       return 'Lebanon'
    if s == "USA":
       return 'United States'
    return s


def is_list_of_lists_non_empty( l_of_l ):
    # Input is a list of lists such as [[]] - which is empty
    # or [ [10,"Ca"], [20,"Uk"] ] -which is non-empty
    if l_of_l:
       for l in l_of_l:
           if l:
              return True
    return False


def load_my_module( module_name, relative_path ):
    """
    Load a module in my own single .py file. Requires Python 3.6+
    Give the name of the module, not the file name.
    Give the path to the module relative to the calling program.
    Requires:
        import importlib.util
        import os
    Use like this:
        readgedcom = load_my_module( 'readgedcom', '../libs' )
        data = readgedcom.read_file( input-file )
    """
    assert isinstance( module_name, str ), 'Non-string passed as module name'
    assert isinstance( relative_path, str ), 'Non-string passed as relative path'

    file_path = os.path.dirname( os.path.realpath( __file__ ) )
    file_path += os.path.sep + relative_path
    file_path += os.path.sep + module_name + '.py'

    assert os.path.isfile( file_path ), 'Module file not found at ' + str(file_path)

    module_spec = importlib.util.spec_from_file_location( module_name, file_path )
    my_module = importlib.util.module_from_spec( module_spec )
    module_spec.loader.exec_module( my_module )

    return my_module


def get_program_options():
    results = dict()

    results['debug'] = False
    results['newworld'] = False
    results['keepcountry'] = False
    results['format'] = 'dot'
    results['infile'] = None
    results['personid'] = None
    results['iditem'] = 'xref'
    results['dates'] = False
    results['colours'] = False
    results['names'] = False
    results['genders'] = False
    results['places'] = False
    results['reverse'] = False
    results['thick'] = 1
    results['libpath'] = '.'

    arg_help = 'Convert gedcom to network graph format.'
    parser = argparse.ArgumentParser( description=arg_help )

    arg_help = 'Show version then exit.'
    parser.add_argument( '--version', action='version', version=get_version() )

    arg_help = 'Id for the person chosen for ancestors or descendents.'
    parser.add_argument( '--personid', type=str, help=arg_help )

    arg_help = 'How to find the person. Default is the gedcom id "xref".'
    arg_help += ' Othewise choose "exid", "refnum", etc.'
    parser.add_argument( '--iditem', default=results['iditem'], type=str, help=arg_help )

    arg_help = 'Colour the country names.'
    parser.add_argument( '--colours', default=results['colours'], action='store_true', help=arg_help )

    arg_help = 'Show dates along with the generation info.'
    parser.add_argument( '--dates', default=results['dates'], action='store_true', help=arg_help )

    arg_help = 'Show birth place along with the generation info.'
    parser.add_argument( '--places', default=results['places'], action='store_true', help=arg_help )

    arg_help = 'Show gender along with the generation info.'
    parser.add_argument( '--genders', default=results['genders'], action='store_true', help=arg_help )

    arg_help = 'Show name along with the generation info.'
    parser.add_argument( '--names', default=results['names'], action='store_true', help=arg_help )

    arg_help = 'Dont perform the country name swapping.'
    parser.add_argument( '--keepcountry', default=results['keepcountry'], action='store_true', help=arg_help )

    arg_help = 'Allow ethnicities based on births in Canada, USA, Australia, etc.'
    parser.add_argument( '--newworld', default=results['newworld'], action='store_true', help=arg_help )

    # in dot files, change direction of the arrows
    arg_help = 'For dot file output, reverse the order of the links.'
    parser.add_argument( '--reverse', default=results['reverse'], action='store_true', help=arg_help )

    # this option can be repeated for extra thickness
    arg_help = 'Increase width of connecting lines'
    parser.add_argument( '--thick', action='count', help=arg_help )

    # maybe this should be changed to have a type which better matched a directory
    arg_help = 'Location of the gedcom library. Default is current directory.'
    parser.add_argument( '--libpath', default=results['libpath'], type=str, help=arg_help )

    arg_help = 'Output debugging to stderr.'
    parser.add_argument( '--debug', default=results['debug'], action='store_true', help=arg_help )

    parser.add_argument('infile', type=argparse.FileType('r') )

    args = parser.parse_args()

    #results['format'] = args.format.lower()
    results['newworld'] = args.newworld
    results['personid'] = args.personid
    results['iditem'] = args.iditem.lower()
    results['colours'] = args.colours
    results['dates'] = args.dates
    results['names'] = args.names
    results['genders'] = args.genders
    results['places'] = args.places
    results['infile'] = args.infile.name
    results['reverse'] = args.reverse
    results['libpath'] = args.libpath
    results['debug'] = args.debug

    # reverse the logic so this is on by default
    results['swap country'] = not args.keepcountry
    #results['not newworld'] = not results['newworld']

    value = args.thick
    if value:
       results['thick'] += value

    # this can't be disabled, for now
    # see where its used for a description
    results['born close'] = True

    return results


def find_person( person, item ):
    # Return the indi identifier of the selected person.
    # It is possible that the selected person is not found
    result = None

    if item == 'xref':
       # ensure the person lookup is the same as what it used in gedcom
       # if given  5  change to  @I5@
       person = 'i' + person.lower()
       person = '@' + person.replace( 'ii', 'i' ) + '@'
       person = person.replace( '@@', '@' )

       for indi in data[ikey]:
           rec_no = data[ikey][indi]['file_record']['index']
           rec_key = data[ikey][indi]['file_record']['key']
           if person == data[rec_key][rec_no]['tag'].lower():
              result = indi
              break

    else:
       found = readgedcom.find_individuals( data, item, person )
       if found:
          # just take the first one
          result = found[0]

    return result


def data_ok():
    # Check that the input parsed data is of the expected formt.
    result = False
    # it is possible to have a tree with no families,
    # but individuals are required
    if ikey in data:
       if len( data[ikey] ) > 0:
          result = True
       else:
          print( 'Data is empty', file=sys.stderr )
    else:
       print( 'Data not correct format.', file=sys.stderr )
    return result


def options_ok( options ):
    # Check that the selected options are usable
    result = True
    if options['format'] != 'dot':
       print( 'Only supporting Graphviz/DOT format', file=sys.stderr )
       result = False
    return result


def dot_header():
    print( 'digraph family {' )
    print( '// Created with gedcom-ancestor-ethnicity ' + get_version() )


def dot_setup():
    if options['colours']:
       print( 'node [shape=plain];' )
    else:
       print( 'node [shape=record];' )
    print( 'edge [penwidth=' + str( options['thick'] ) + '];' )
    print( 'rankdir=RL;' )


def dot_trailer():
    print( '}' )


def make_dot_itag( n ):
    return 'i' + str( n )


def make_dot_ftag( n ):
    return 'f' + str( n )


def get_basic_info( indi ):
    # Return dict of persons info: name, dates, location, etc.
    # dates could be one of ( birth - death ) or (birth-) or (-death)
    # or empty string if both dates are empty
    # location is birth location or empty string

    results = dict()

    def get_event_data( indi_data, tag ):
        # "best" year for birth, death, ...
        # or empty string

        results = dict()

        results['date'] = ''
        results['place'] = ''

        best = 0
        if readgedcom.BEST_EVENT_KEY in indi_data:
           if tag in indi_data[readgedcom.BEST_EVENT_KEY]:
              best = indi_data[readgedcom.BEST_EVENT_KEY][tag]
        if tag in indi_data:
           if indi_data[tag][best]['date']['is_known']:
              results['date'] = str( indi_data[tag][best]['date']['min']['year'] )
           if 'plac' in indi_data[tag][best]:
              results['place'] = indi_data[tag][best]['plac']

        return results

    results['name'] = data[ikey][indi]['name'][0]['display']
    results['encoded name'] = data[ikey][indi]['name'][0]['html']

    tag = 'sex'
    results['gender'] = ''
    if tag in data[ikey][indi]:
       results['gender'] = data[ikey][indi][tag][0]

    tag = 'nati'
    results['nationality'] = ''
    if tag in data[ikey][indi]:
       # assume only 1 nationality, the first one
       if 'plac' in data[ikey][indi][tag][0]:
          place = data[ikey][indi][tag][0]['plac']
          results['nationality'] = place

    results['dates'] = ''

    birth = get_event_data( data[ikey][indi], 'birt' )
    death = get_event_data( data[ikey][indi], 'deat' )

    birth_year = birth['date'].strip()
    death_year = death['date'].strip()

    if birth_year or death_year:
       results['dates'] = '(' + birth_year +'-'+ death_year + ')'

    results['place'] = birth['place']

    return results


def show_ethnicity( items ):
    # Return a string of the ethnicity list
    # Input such as [ [50, 'France'], [20, 'Spain'], [30, 'England'] ]
    # Becomes '50% France newline 20% Spain newline 30% England'
    #
    # Might not add up to 100

    by_percent = dict()

    out = ''
    if is_list_of_lists_non_empty( items ):
       for item in items:
           if item:
              percent = round( item[0] )
              country = item[1]
              if percent < 1:
                 percent = 1
              if percent > 100:
                 percent = 100

              if percent not in by_percent:
                 by_percent[percent] = []
              by_percent[percent].append( country )

       percentages = sorted( by_percent.keys(), reverse=True )
       for percent in percentages:
           countries = sorted( by_percent[percent] )
           for country in countries:
               display = str(percent) + '% ' + country

               if options['colours']:
                  out += '<tr><td bgcolor="' + country_colour[country] + '">'
                  out += display
                  out += '</td></tr>'

               else:
                  out += line_break + display

    return out


def draw_family( child_tag, fam, parents ):
    # Output the family to the DOT file

    fam_tag = make_dot_ftag( fam )

    out = fam_tag + ' [label='

    if options['colours']:
       out += '<<table border="1" cellborder="0" cellspacing="0">'
    else:
       out += '"'

    first = True
    for partner in partner_types:
        if parents[partner]:
           indi = parents[partner]
           tag = make_dot_itag( indi )
           if options['colours']:
              out += '\n    <tr><td port="' + tag + '">'
              out += ancestors[indi]['display'] + '</td></tr>'
           else:
              out += '<' + tag + '>'
              out += ancestors[indi]['display']
           out += show_ethnicity( ancestors[indi]['ethnicity'] )
        else:
           # partner is unknown
           if options['colours']:
              out += '\n    <tr><td>?</td></tr>'
           else:
              # the question mark stands for "unknown person"
              out += '<0>?'
        if first:
           # 'u' matches center of family structure
           # potentially marriage info could go in here
           if options['colours']:
              out += '\n    <tr><td port="u" bgcolor="grey">&mdash;</td></tr>'
           else:
              out += '|<u>|'

        first = False

    if options['colours']:
       out += '\n</table>>'
    else:
       out += '"'
    out += '];'
    print( out )

    # now connect the family to the child

    fam_link = fam_tag + ':u'
    child_link = child_tag

    if options['reverse']:
       print( child_link + ' -> ' + fam_link + ';' )
    else:
       print( fam_link + ' -> ' + child_link + ';' )


def draw_person( indi ):
    # Output the person to the DOT file

    tag = make_dot_itag( indi )
    out = tag
    out += ' [label='
    if options['colours']:
       out += '<<table border="1" cellborder="0" cellspacing="0">'
       out += '\n    <tr><td port="i">' + ancestors[indi]['display'] + '</td></tr>'
       out += show_ethnicity( ancestors[indi]['ethnicity'] )
       out += '\n</table>>'
    else:
       out += '"<i>'
       out += ancestors[indi]['display']
       out += show_ethnicity( ancestors[indi]['ethnicity'] )
       out += '"'
    out += '];'
    print( out )
    return tag


def output_ancestors( child_tag, child, path ):
    # Run through ancestors to output each family

    fam = ancestors[child]['famc']
    if fam:
        fam_tag = make_dot_ftag( fam )

        parents = dict()
        for partner in partner_types:
            parents[partner] = None
            if partner in data[fkey][fam]:
               parents[partner] = data[fkey][fam][partner][0]

        # skip the weird condition where family is set but no parents
        if parents:
           # connect family to child
           draw_family( child_tag, fam, parents )

           # continue backwards
           for partner in parents:
               if parents[partner]:
                  partner_indi = parents[partner]
                  if partner_indi not in path:
                     # parents will connect back to this person as the child
                     tag = fam_tag + ':' + make_dot_itag( partner_indi )
                     output_ancestors( tag, partner_indi, path + [partner_indi] )


def output( picked_person ):
    # Start outputing
    tag = draw_person( picked_person )
    output_ancestors( tag + ':i', picked_person, [picked_person] )


def escape_quotes( s ):
    # Handle the names and locations which will be embedded in quoted strings
    # in the output file
    return s.replace( '"', '&quot;' ).replace( "'", "&apos;" )


def get_country( place ):
    result = place.split(',')[-1]
    if options['swap country']:
       # special case
       if place.endswith( ', UK' ):
          result = place.replace( ', UK', '' ).split(',')[-1]
       if place.endswith( ', United Kingdom' ):
          result = place.replace( ', United Kingdom', '' ).split(',')[-1]
       result = country_swap( result.strip() )
    return result.strip()


def gather_info( g, indi ):
    global ancestors
    global country_colour
    global i_colour
    # Collect info for each ancestor

    def set_country_colour( country ):
        global country_colour
        global i_colour
        if country and options['colours']:
           if country not in country_colour:
              i_colour += 1
              if i_colour >= n_colours:
                 i_colour = 0
              country_colour[country] = colours[i_colour]

    info = get_basic_info( indi )

    # added value
    info['g'] = g  #generation

    info['famc'] = None #family id of parents
    if 'famc' in data[ikey][indi]:
       info['famc'] = data[ikey][indi]['famc'][0]

    country = ''
    if info['place']:
       country = get_country( info['place'] )
       set_country_colour( country )
    info['country'] = readgedcom.convert_to_html( country )

    # nationality is a place which could be a whole place name
    # that needs to be reduced to the country
    country = ''
    if info['nationality']:
       country = get_country( info['nationality'] )
       set_country_colour( country )
    info['nationality'] = readgedcom.convert_to_html( country )

    # make what will be shown on the chart
    display = str(g)
    if options['genders']:
       display += line_break + info['gender']
    if options['names']:
       display += line_break + escape_quotes( info['encoded name'] )
    if options['dates']:
       display += line_break + info['dates']
    if options['places']:
       display += line_break + escape_quotes( readgedcom.convert_to_html(info['place']) )

    info['display'] = display

    # get ready for the computed values
    info['ethnicity'] = []

    ancestors[indi] = info


def setup_ancestors( g, family, path ):
    global ancestors
    # Start collecting basic info
    if family:
       for partner in partner_types:
           if partner in data[fkey][family]:
              indi = data[fkey][family][partner][0]
              if indi in path:
                 print( '! Loop detected for', indi, file=sys.stderr )
              else:
                 gather_info( g, indi )
                 setup_ancestors( g+1, ancestors[indi]['famc'], path + [indi] )


def setup_individuals( g, indi ):
    global ancestors
    # Gather and format information for every ancestor, indexed by id

    gather_info( g, indi )
    setup_ancestors( g+1, ancestors[indi]['famc'], [indi] )


def compute_childs_ethnicity( list_of_e, n_parents ):
    # A child gets half from each parent
    # But if only one parent is supplying data, then make it 100%
    results = []
    by_country = dict()
    for e in list_of_e:
        if e:
           country = e[1]
           if country not in by_country:
              by_country[country] = 0.0
           by_country[country] += e[0] / n_parents
    for country in by_country:
        results.append( [by_country[country], country] )
    return results


def ancestor_ethnicity( indi, indent, path ):
    global ancestors
    # Compute the ethnicity for each person.
    # Working from oldest to newest, carrying the oldest down through the descandants

    def from_self():
        # prefer nationality over country
        tag = 'nationality'
        if ancestors[indi][tag]:
           return [[ 100.0, ancestors[indi][tag] ]]
        tag = 'country'
        if ancestors[indi][tag]:
           if options['newworld']:
              return [[ 100.0, ancestors[indi][tag] ]]
           else:
              country = ancestors[indi][tag]
              if country not in newworld_places:
                 return [[ 100.0, country ]]
              else:
                 if options['debug']:
                    print( indent, 'ignoring new world:', country, file=sys.stderr )
        return empty_ethnicity

    def one_parent():
        # return list of parent ethnicities if there has been a change so that both have values
        changed = False
        result = dict()

        if options['debug']:
           print( indent, more_indent, 'only one parent', file=sys.stderr )

        # which parent is missing the value
        missing_e = ''
        other = ''
        for partner in partner_types:
            if partner in parent_has_ethnicity:
               result[partner] = parent_ethnicity[partner]
               other = partner
            else:
               result[partner] = empty_ethnicity
               missing_e = partner

        if options['debug']:
           print( indent, more_indent, 'parent missing:', missing_e, file=sys.stderr )

        if options['born close']:
           if options['debug']:
              print( indent, more_indent, 'try born-close on parents', file=sys.stderr )
           # If one partner doesn't have an ethnicity,
           # assume the birth location of the other on the chance that they
           # were born in the same country
           # It's probably better than nothing coming from that one parent
           country = ''
           if other in parent_has_place:
              country = parent_has_place[other]
              if country in newworld_places and not options['newworld']:
                 if options['debug']:
                    print( indent, more_indent, 'ignoring new world:', country, file=sys.stderr )
                 country = ''
              if country:
                 if options['debug']:
                    print( indent, more_indent, more_indent, 'country via parent', other, 'as', country, file=sys.stderr )
                 result[missing_e] = [ [100.0, country] ]
                 changed = True
        return [ changed, result ]

    def at_least_one_parent():
        # at least one, and the other might have been added
        n = 0
        from_parents = []
        for partner in partner_types:
            if partner in parent_has_ethnicity:
               if is_list_of_lists_non_empty( parent_ethnicity[partner] ):
                  n += 1
                  for e in parent_ethnicity[partner]:
                      from_parents.append( e )
        if options['debug']:
           print( indent, more_indent, n, from_parents, file=sys.stderr )
           print( indent, more_indent, 'about to compute for child', file=sys.stderr )

        return compute_childs_ethnicity( from_parents, n )

    def collect_from_parents():
        # count parents and parents with ethnicity
        n = 0
        n_with = 0
        for partner in partner_types:
            parent_has_indi[partner] = None
            parent_ethnicity[partner] = empty_ethnicity
            parent_has_ethnicity[partner] = False

            if partner in data[fkey][fam]:
               n += 1
               partner_indi = data[fkey][fam][partner][0]
               parent_has_indi[partner] = partner_indi
               parent_has_place[partner] = None

               if partner_indi in path:
                  # supply what was previously computed
                  # without going to parents
                  if options['debug']:
                     print( indent, more_indent, '! Loop detected', file=sys.stderr )
                     print( indent, more_indent, 'results will be unpredictable', file=sys.stderr )

                  parent_ethnicity[partner] = ancestors[partner_indi]['ethnicity']

               else:
                  # collect values supplied by the older generation

                  parent_ethnicity[partner] = ancestor_ethnicity( partner_indi, indent + more_indent + ' ', path + [partner_indi])

               if options['debug']:
                  print( '', file=sys.stderr )
                  print( indent, 'return from', partner, indi, ancestors[partner_indi]['name'], file=sys.stderr )
                  print( indent, more_indent, 'with', parent_ethnicity[partner], file=sys.stderr )

               place = ancestors[partner_indi]['country']
               if place:
                  parent_has_place[partner] = place

               if is_list_of_lists_non_empty( parent_ethnicity[partner] ):
                  n_with += 1
                  parent_has_ethnicity[partner] = True

        return [ n, n_with ]

    def check_conflict_with_parents():
        # ethnicity fact conflict conflict between child and parents,
        # if the child has a nati fact vs what's coming from parents
        # report a warning if found
        if ancestors[indi]['nationality']:
           parent_has = False
           found = False
           nati = ancestors[indi]['nationality']
           for from_parents in e_for_indi:
               if from_parents:
                  parent_has = True
                  if nati == from_parents[1]:
                     found = True
                     break
           if parent_has and not found:
              print( '', file=sys.stderr )
              print( '!Warning: Child has different ethnicity (vis NATI fact) than parents', file=sys.stderr )
              print( '!   ', indi, ancestors[indi]['name'], 'having:', nati, file=sys.stderr )
              print( '!   ', 'parents giving:', e_for_indi, file=sys.stderr )

    more_indent = '  '

    if options['debug']:
       print( '', file=sys.stderr )
       print( indent, 'entered ancestor-eth for', indi, ancestors[indi]['name'], file=sys.stderr )

    # start with nothing for this person
    e_for_indi = empty_ethnicity

    fam = ancestors[indi]['famc']
    if fam:
       if options['debug']:
          print( indent, more_indent, 'within fam', fam, file=sys.stderr )

       # examine the input person's parents

       parent_ethnicity = dict()
       parent_has_place = dict()
       parent_has_ethnicity = dict()
       parent_has_indi = dict()

       parent_counts = collect_from_parents()

       n_parents = parent_counts[0]
       n_parents_with = parent_counts[1]

       if options['debug']:
          print( '', file=sys.stderr )
          print( indent, 'back to', indi, ancestors[indi]['name'], file=sys.stderr )
          print( indent, more_indent, 'after parent loop', parent_ethnicity, file=sys.stderr )

       if n_parents_with == 0:
          # nothing from either parent
          # see if this person can get its own estimate
          if options['debug']:
             print( indent, more_indent, 'nothing from parents', file=sys.stderr )
          e_for_indi = from_self()

       else:
          if options['debug']:
             print( indent, more_indent, 'at least one parent gave ethnicity', file=sys.stderr )

          if (n_parents_with == 1) and (n_parents == 2):
             # possibly change into both, iff both parents exist
             change_result = one_parent()

             message = 'no change'
             if change_result[0]:
                message = 'change to other parent'
                # set both now that one was changed
                # also, set that parent to have this for the final display
                for partner in partner_types:
                    # this setting was from before the change
                    if not parent_has_ethnicity[partner]:
                       e = change_result[1][partner]
                       parent_ethnicity[partner] = e
                       parent_has_ethnicity[partner] = True
                       parent_indi = parent_has_indi[partner]
                       ancestors[parent_indi]['ethnicity'] = e
             if options['debug']:
                print( indent, more_indent, more_indent, message, file=sys.stderr )

          if n_parents_with == 2:
             # no need to do anything
             if options['debug']:
                print( indent, more_indent, 'both parents', file=sys.stderr )

          e_for_indi = at_least_one_parent()

          check_conflict_with_parents()

    else:
      # top of the tree, set this, then start rewinding back to start person
      if options['debug']:
         print( '', file=sys.stderr )
         print( indent, 'top of tree', indi, ancestors[indi]['name'], file=sys.stderr )
      e_for_indi = from_self()

    if options['debug']:
       print( indent, more_indent, 'saving and returning', e_for_indi, file=sys.stderr )

    # save for final display
    ancestors[indi]['ethnicity'] = e_for_indi

    # and pass backwards for children

    return e_for_indi


def setup_ethnicity( indi ):
    global ancestors
    # return value can be thrown away because it would be for the child of the start,
    ancestor_ethnicity( indi, '', [indi] )


options = get_program_options()

readgedcom = load_my_module( 'readgedcom', options['libpath'] )

ikey = readgedcom.PARSED_INDI
fkey = readgedcom.PARSED_FAM

colours = ['#ffc4bd', '#89fd91', '#fffea6', '#caddff', '#7ef1ff', '#ffb1ff' ]
colours.extend( ['#c3f34a', '#ffdee0', '#e8e800', '#dcbeff', '#f3eebc' ] )
colours.extend( ['#aaffc3', '#72c9ae', '#e3e57e' ] )
n_colours = len( colours )

# this is used throughout, to keep the ordering consistent
partner_types = [ 'husb', 'wife' ]

data = readgedcom.read_file( options['infile'] )

# for dot files
line_break = '\\n'
if options['colours']:
   line_break = '<br/>'

# ethnicities are a list of lists
empty_ethnicity = [[]]


if data_ok():
   if options_ok( options ):
      indi = find_person( options['personid'], options['iditem'] )
      if indi is None:
         print( 'Did not locate specified person', options['personid'], 'in', options['iditem'], file=sys.stderr )
         sys.exit(1)
      else:
         setup_individuals( 0, indi )
         setup_ethnicity( indi )
         dot_header()
         dot_setup()
         output( indi )
         dot_trailer()

         if options['debug']:
            print( '', file=sys.stderr )
            print( 'finished', file=sys.stderr )
