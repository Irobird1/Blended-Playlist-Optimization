import pandas as pd
import pulp
from pathlib import Path

def read_input1(in_file):
    df = pd.read_excel(in_file)

    needed_data = df[["Song 1 Title (& artist)", "Song 1 Rating",
                    "Song 2 Title (& artist)", "Song 2 Rating",
                    "Song 3 Title (& artist)", "Song 3 Rating",
                    "Song 4 Title (& artist)", "Song 4 Rating",
                    "Song 5 Title (& artist)", "Song 5 Rating"]]

    songs = []
    for row in needed_data.values:
        for i in range(0, 5):
            song_parts = []

            song_info = row[2*i]
            if "/" in song_info:
                song_title, song_artist = [s.strip() for s in song_info.split("/")]
            elif "-" in song_info:
                if "ti-as" in song_info.lower():
                    song_title = "Ce Ti-as Face (Selecta)"
                    song_artist = "Anda Adam"
                else:
                    song_title, song_artist = [s.strip() for s in song_info.split("-")]
            elif "(" in song_info:
                if "bam bam" not in song_info.lower():
                    if "(Reprise)" in song_info:
                        song_title = "Wait for Me (Reprise)"
                        song_artist = "Hadestown Original Broadway Company"
                    else:
                        song_title, song_artist = [s.strip() for s in song_info.split("(")]
                        if song_info.rstrip()[-1] == ")":    #### In case parentheses are not the last character
                            song_artist = song_artist[:-1].strip()
            elif " by " in song_info:
                song_title, song_artist = [s.strip() for s in song_info.split(" by ")]
            elif "|" in song_info:
                song_title, song_artist = [s.strip() for s in song_info.split("|")]
            elif "NHH Ye" == song_info.strip():
                song_title = "NHH"
                song_artist = "Ye"
            elif "Dancing on My Own" in song_info:
                song_title = "Dancing on My Own"
                song_artist = "Calum Scott"
            elif "gonna find another" in song_info:
                song_title = "I'm Gonna Find Another You"
                song_artist = "John Mayer"
            elif "Housewife" in song_info:
                song_title = "Housewife"
                song_artist = "Tate McRae"
            elif "Nostalgia" in song_info:
                song_title = "Nostalgia"
                song_artist = "Tate McRae"
            elif "All I Ask" in song_info:
                song_title = "All I Ask"
                song_artist = "Adele"
            elif "Sky" in song_info:
                song_title = "Sky"
                song_artist = "Playboi Carti"
            elif "B.O.A.T" in song_info:
                song_title = "B.O.A.T."
                song_artist = "Camila Cabello"
            elif "4 u" in song_info:
                song_title = "Good 4 U"
                song_artist = "Olivia Rodrigo"
            elif "happier" in song_info:
                song_title = "Happier"
                song_artist = "Olivia Rodrigo"
            elif "traitor" in song_info:
                song_title = "Traitor"
                song_artist = "Olivia Rodrigo"
            elif "vampire" in song_info:
                song_title = "Vampire"
                song_artist = "Olivia Rodrigo"
            else:
                print(song_info)
                song_title = "UNKNOWN"
                song_artist = "UNKNOWN"

            song_parts.append(song_title)
            song_parts.append(song_artist)
            song_score = row[2*i+1]
            song_parts.append(song_score)

            songs.append(song_parts)
    return songs

def LP_select_songs():
    """ FIRST LP: INCLUSION
    
        Chooses a given number of songs that maximizes satisfaction from given data
    """
    input_fname = "CSCI-2907 Music Optimization Survey (Responses).xlsx"
    data = read_input1(input_fname)
    PLAYLIST_LENGTH = 15

    # LP definition
    include = pulp.LpProblem("include", pulp.LpMaximize)

    # Creating LP variables
    vars = []
    for var in range(len(data)):
        vars.append(include.add_variable(data[var][0]+"$"+data[var][1]+"$"+str(data[var][2]), cat=pulp.LpBinary))

    # Creating LP constraints
    total_included = pulp.lpSum(vars)
    include.addConstraint(total_included == PLAYLIST_LENGTH)

    # Setting LP objective
    total_score = pulp.lpSum(int(var.name[-1]) * var for var in vars)
    include.setObjective(total_score)

    # Solves which songs to include from given data and writes playlist to a file
    #status1 = include.solve()
    status1 = include.solve(pulp.PULP_CBC_CMD())    #### For Jason and Robert
    with open(Path(__file__).parent / "included_songs.txt", "w") as solution:
        for var in vars:
            if var.varValue == 1:
                print(var)
                solution.write(var.name+"\n")
    print("Total Satisfaction: " + str(pulp.value(total_score)))


def read_input2(in_file):
    """ Parses input file into a list of lists """
    output = []
    fin = open(in_file, "r")
    for line in fin.read().split("\n"):
        output.append(line.split("$"))
    fin.close()
    return output[:-1]

def LP_order_songs_avg_score2():
    """ SECOND LP: ORDERING

        Sequences the chosen songs from the inclusion LP to maximize the average between two consecutive songs
    """
    inputs = read_input2(Path(__file__).parent / "included_songs.txt")
    #print(inputs)

    # LP definition
    sequence = pulp.LpProblem("sequence", pulp.LpMaximize)

    # LP variables
    ## Adds a variable for each slot in a nxn matrix for n songs
    ## Rows (y) = the song
    ## Columns (x) = the spot in the rotation
    vars = []
    for y in range(len(inputs)):
        row = []
        for x in range(len(inputs)):
            row.append(sequence.add_variable(str(y)+"$"+str(x), cat=pulp.LpBinary))
        vars.append(row)
    min_average = sequence.add_variable("min_avg", lowBound=None, cat=pulp.LpContinuous)

    # LP constraints and objective
    ## Each song must be chosen exactly once
    for y in range(len(inputs)):
        positions = 0
        for x in range(len(inputs)):
            positions += vars[y][x]
        sequence.addConstraint(positions == 1)
    ## Each position must have exactly one song
    for x in range(len(inputs)):
        positions = 0
        for y in range(len(inputs)):
            positions +=vars[y][x]
        sequence.addConstraint(positions == 1)
    ## Identify consecutive songs
    for x in range(len(inputs)-1):
        for a in range(len(inputs)):
            for b in range(len(inputs)):
                if not (a == b):
                    # consecutive_pair = 1 when this ordered pair is used and 0 otherwise
                    consecutive_pair = sequence.add_variable(f"({a},{b})@{x}", cat=pulp.LpBinary)
                    # consecutive_pair can only be 1 when used by both
                    sequence.addConstraint(consecutive_pair <= vars[a][x])
                    sequence.addConstraint(consecutive_pair <= vars[b][x+1])
                    # consecutive_pair must be 1 when used by both
                    sequence.addConstraint(consecutive_pair >= vars[a][x] + vars[b][x+1] - 1)

                    # Score = score for song * if we use it
                    twosongavgscore = (float(inputs[a][2]) + float(inputs[b][2]))/2.0
                    sequence.addConstraint(min_average <= twosongavgscore + 20 * (1 - consecutive_pair))
    sequence.setObjective(min_average)

    # Solves the order of songs and writes to a file
    #status = sequence.solve()
    status = sequence.solve(pulp.PULP_CBC_CMD())    #### For Jason and Robert
    print("Total Average: "+str(pulp.value(min_average)))
    with open(Path(__file__).parent / "maximize_average_order.txt", "w") as solution:
        for x in range(len(inputs)):
            for a in range(len(inputs)):
                if vars[a][x].varValue == 1:
                    print(f"Position {x + 1}: {'$'.join(inputs[a])}")    # Use x + 1 to move from 0 to 1 index
                    solution.write(f"{'$'.join(inputs[a])}"+"\n")


def LP_order_songs_avg_score3():
    """ SECOND LP: ORDERING

        Sequences the chosen songs from the inclusion LP to maximize the average between three consecutive songs
    """
    inputs = read_input2(Path(__file__).parent / "included_songs.txt")
    #print(inputs)

    # LP definition
    sequence = pulp.LpProblem("sequence", pulp.LpMaximize)

    # LP variables
    ## Adds a variable for each slot in a nxn matrix for n songs
    ## Rows (y) = the song
    ## Columns (x) = the spot in the rotation
    vars = []
    for y in range(len(inputs)):
        row = []
        for x in range(len(inputs)):
            row.append(sequence.add_variable(str(y)+"$"+str(x), cat=pulp.LpBinary))
        vars.append(row)
    min_average = sequence.add_variable("min_avg", lowBound=None, cat=pulp.LpContinuous)

    # LP constraints and objective
    ## Each song must be chosen exactly once
    for y in range(len(inputs)):
        positions = 0
        for x in range(len(inputs)):
            positions += vars[y][x]
        sequence.addConstraint(positions == 1)
    ## Each position must have exactly one song
    for x in range(len(inputs)):
        positions = 0
        for y in range(len(inputs)):
            positions +=vars[y][x]
        sequence.addConstraint(positions == 1)
    ## Identify consecutive songs
    for x in range(len(inputs)-2):
        for a in range(len(inputs)):
            for b in range(len(inputs)):
                for c in range(len(inputs)):
                    if not (a == b) and not (a == c) and not (b == c):
                        # consecutive_pair = 1 when this ordered pair is used and 0 otherwise
                        consecutive_pair = sequence.add_variable(f"({a},{b},{c})@{x}", cat=pulp.LpBinary)
                        # consecutive_pair can only be 1 when used by both
                        sequence.addConstraint(consecutive_pair <= vars[a][x])
                        sequence.addConstraint(consecutive_pair <= vars[b][x+1])
                        sequence.addConstraint(consecutive_pair <= vars[c][x+2])
                        # consecutive_pair must be 1 when used by both
                        sequence.addConstraint(consecutive_pair >= vars[a][x] + vars[b][x+1] + vars[c][x+2] - 2)

                        # Score = score for song * if we use it
                        threesongavgscore = (float(inputs[a][2]) + float(inputs[b][2]) + float(inputs[c][2]))/3.0
                        sequence.addConstraint(min_average <= threesongavgscore + 20 * (1 - consecutive_pair))
    sequence.setObjective(min_average)

    # Solves the order of songs and writes to a file
    #status = sequence.solve()
    status = sequence.solve(pulp.PULP_CBC_CMD())    #### For Jason and Robert
    print("Total Average: "+str(pulp.value(min_average)))
    with open(Path(__file__).parent / "maximize_average_order.txt", "w") as solution:
        for x in range(len(inputs)):
            for a in range(len(inputs)):
                if vars[a][x].varValue == 1:
                    print(f"Position {x + 1}: {'$'.join(inputs[a])}")    # Use x + 1 to move from 0 to 1 index
                    solution.write(f"{'$'.join(inputs[a])}"+"\n")





LP_select_songs()
LP_order_songs_avg_score2()
#LP_order_songs_avg_score3()
