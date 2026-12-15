#!/usr/bin/python3

"""
Convert a genealogy gedcom file into a display of ancestor
number and place for display in a network visualization too.

This code is released under the MIT License: https://opensource.org/licenses/MIT
Copyright (c) 2026 John A. Andrea

No support provided.
"""

import sys
import argparse
import importlib.util
import os


def get_version():
    return '0.1'


def setup_country_swap():
    results = dict()
    results['Syria'] = 'Lebanon'
    return results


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

    results['keepcountry'] = False
    results['format'] = 'dot'
    results['infile'] = None
    results['personid'] = None
    results['iditem'] = 'xref'
    results['dates'] = False
    results['name'] = False
    results['gender'] = False
    results['place'] = False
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

    arg_help = 'Show dates along with the generation info.'
    parser.add_argument( '--dates', default=results['dates'], action='store_true', help=arg_help )

    arg_help = 'Show birth place along with the generation info.'
    parser.add_argument( '--place', default=results['place'], action='store_true', help=arg_help )

    arg_help = 'Show gender along with the generation info.'
    parser.add_argument( '--gender', default=results['gender'], action='store_true', help=arg_help )

    arg_help = 'Show name along with the generation info.'
    parser.add_argument( '--name', default=results['name'], action='store_true', help=arg_help )

    arg_help = 'Dont perform the country name swapping.'
    parser.add_argument( '--keepcountry', default=results['keepcountry'], action='store_true', help=arg_help )

    # in dot files, change direction of the arrows
    arg_help = 'For dot file output, reverse the order of the links.'
    parser.add_argument( '--reverse', default=results['reverse'], action='store_true', help=arg_help )

    # this option can be repeated for extra thickness
    arg_help = 'Increase width of connecting lines'
    parser.add_argument( '--thick', action='count', help=arg_help )

    # maybe this should be changed to have a type which better matched a directory
    arg_help = 'Location of the gedcom library. Default is current directory.'
    parser.add_argument( '--libpath', default=results['libpath'], type=str, help=arg_help )

    parser.add_argument('infile', type=argparse.FileType('r') )

    args = parser.parse_args()

    #results['format'] = args.format.lower()
    results['personid'] = args.personid
    results['iditem'] = args.iditem.lower()
    results['dates'] = args.dates
    results['name'] = args.name
    results['gender'] = args.gender
    results['place'] = args.place
    results['infile'] = args.infile.name
    results['reverse'] = args.reverse
    results['libpath'] = args.libpath

    # reverse the logic to this is on by default
    results['swapcountry'] = not args.keepcountry

    value = args.thick
    if value:
       results['thick'] += value

    return results


def find_person( person, item ):
    # it is possible that the selected person is not found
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
    result = True
    if options['format'] != 'dot':
       print( 'Only supporting dot format', file=sys.stderr )
       result = False
    return result


def dot_header():
    print( 'digraph family {' )


def dot_setup( thickness ):
    print( 'node [shape=record];' )
    print( 'edge [penwidth=' + str( thickness ) + '];' )
    print( 'rankdir=RL;' )


def dot_trailer():
    print( '}' )


def make_dot_itag( n ):
    return 'i' + str( n )


def make_dot_ftag( n ):
    return 'f' + str( n )


def get_indi_data( indi ):
    # return [ gender, dates, location ]
    # where dates could be one of ( birth - death ) or (birth-) or (-death)
    # or empty string if both dates are empty
    # where location is birth location or empty string

    def get_indi_data_detail( indi_data, tag ):
        # return [ date, location ]
        # "best" year for birth, death, ...
        # or empty string

        date = ''
        location = ''

        best = 0
        if readgedcom.BEST_EVENT_KEY in indi_data:
           if tag in indi_data[readgedcom.BEST_EVENT_KEY]:
              best = indi_data[readgedcom.BEST_EVENT_KEY][tag]
        if tag in indi_data:
           #print( indi_data[tag][best] )
           if indi_data[tag][best]['date']['is_known']:
              date = str( indi_data[tag][best]['date']['min']['year'] )
              if 'plac' in indi_data[tag][best]:
                 location = indi_data[tag][best]['plac']

        return [ date, location ]

    gender = '@'

    dates = ''
    birth_data = get_indi_data_detail( data[ikey][indi], 'birt' )
    death_data = get_indi_data_detail( data[ikey][indi], 'deat' )

    birth_year = birth_data[0].strip()
    death_year = death_data[0].strip()

    birth_loc = birth_data[1]

    if birth_year or death_year:
       dates = '(' + birth_year +'-'+ death_year + ')'

    return [ gender, dates, birth_loc ]


def format_person( g, info ):
    out = ''
    out += str(g) #generation
    #out += info[0] #gender
    if options['dates']:
       out += '\\n' + info[1]  #dates
    out += '\\n' + info[2] #place
    # need to escape double quotes -to fix ???
    return out.replace( '"', '?' )


def draw_family( g, child_tag, fam, partner_keys, parents ):
    def get_info( indi ):
        out = '<' + make_dot_itag( indi ) + '>'
        return out + format_person( g, get_indi_data( indi ) )
    def empty_info():
        return '<0>'

    fam_tag = make_dot_ftag( fam )

    out = fam_tag + ' [label="'

    first = True
    for partner in partner_keys:
        if parents[partner]:
           out += get_info( parents[partner] )
        else:
           out += empty_info()
        if first:
           # 'u' matches center of family structure
           out += '|<u>|'  # potentially marriage date could go in here
        first = False

    out += '"];'
    print( out )

    # now connect the family to the child

    fam_link = fam_tag + ':u'
    child_link = child_tag

    if options['reverse']:
       print( child_link + ' -> ' + fam_link + ';' )
    else:
       print( fam_link + ' -> ' + child_link + ';' )


def draw_person( g, indi ):
    out = '<' + make_dot_itag( indi ) + '>'
    out += ' [label="<i>'
    out += format_person( g, get_indi_data( indi ) )
    out += '"];'
    print( out )


def output_ancestors( g, child_tag, child ):
    partners = [ 'husb', 'wife' ]

    if 'famc' in data[ikey][child]:
        fam = data[ikey][child]['famc'][0]

        parents = dict()
        known = False
        for partner in partners:
            parents[partner] = None
            if partner in data[fkey][fam]:
               known = True
               parents[partner] = data[fkey][fam][partner][0]

        # skip the weird condition where family is set but no parents
        if known:
           # connect family to child
           draw_family( g, child_tag, fam, partners, parents )

           # continue backwards
           for partner in partners:
               if parents[partner]:
                  # parents will connect back to this person as the child
                  tag = make_dot_ftag( fam ) + ':' + make_dot_itag( parents[partner] )
                  output_ancestors( g+1, tag, parents[partner] )


def output( g, picked_person ):
    draw_person( g, picked_person )
    tag = make_dot_itag( picked_person ) + ':i'
    output_ancestors( g+1, tag, picked_person )


def setup_ancestors( g, family ):
    if family:
       for partner in [ 'husb', 'wife' ]:
           if partner in data[fkey][family]:
              ancestors[partner] = format_info( g, partner )
              setup_ancestors( g+1, ancestors['famc'] )
    

def setup_individuals( g, indi ):
    global ancestors
    # gather and format information for every ancestor, indexed by id

    ancestors[indi] = format_info( g, indi )
    setup_ancestors( g+1, ancestors['famc'] )


options = get_program_options()

readgedcom = load_my_module( 'readgedcom', options['libpath'] )

ikey = readgedcom.PARSED_INDI
fkey = readgedcom.PARSED_FAM

data = readgedcom.read_file( options['infile'] )

# info about ancestors, global
ancestors = dict()

if data_ok():
   if options_ok( options ):
      indi = find_person( options['personid'], options['iditem'] )
      if indi is None:
         print( 'Did not locate specified person', options['personid'], 'in', options['iditem'], file=sys.stderr )
         sys.exit(1)
      else:
         setup_individuals( 0, indi )
         dot_header()
         dot_setup( options['thick'] )
         output( indi, ancestors )
         dot_trailer()
