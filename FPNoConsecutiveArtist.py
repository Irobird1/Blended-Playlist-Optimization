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
            error = False    #### FLAG IF INFORMATION NOT PARSED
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
                error = True
            if error:
                break
            song_parts.append(song_title)
            song_parts.append(song_artist)
            song_score = row[2*i+1]
            song_parts.append(song_score)

            songs.append(song_parts)
    return songs

def LP_select_songs(playlistLength):
    """ FIRST LP: INCLUSION
    
        Chooses a given number of songs that maximizes satisfaction from given data
    """
    input_fname = "CSCI-2907 Music Optimization Survey (Responses).xlsx"
    data = read_input1(input_fname)
    PLAYLIST_LENGTH = playlistLength
    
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

def LP_order_songs_avg_score(amountOfConsecutive):
    """ SECOND LP: ORDERING
    
        Sequences the chosen songs from the inclusion LP to maximize the average between n consecutive songs
    """
    inputs = read_input2(Path(__file__).parent / "included_songs.txt")

    # Number of n consecutive songs you want to optimize the average for
    AMOUNT_OF_CONSECUTIVE = amountOfConsecutive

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
    ### Breaks into groups based on the value for amountOfConsecutive
    ### x designates the first song in the playlist
    for x in range(len(inputs) - AMOUNT_OF_CONSECUTIVE + 1):
        groupAverage = 0
        ### a designates the location of the song we are examining in the playlist
        for a in range(AMOUNT_OF_CONSECUTIVE):
            ### Loops through the actual songs & adds their happiness scores divided by amountOfConsecutive
            ### Then it multiplies this by 1 if the song is in the position in the group or 0 if not
            for b in range(len(inputs)):
                groupAverage += (float(inputs[b][2]) / AMOUNT_OF_CONSECUTIVE) * vars[b][x+a]
        sequence.addConstraint(min_average <= groupAverage)
    ## No consecutive artists
    artists = []
    for song in inputs:
        artist = song[1]
        if artist not in artists:
            artists.append(artist)

    for artist in artists:
        for x in range(len(inputs) - 1):
            currentArtist = 0
            for a in range(len(inputs)):
                if inputs[a][1] == artist:
                    currentArtist += vars[a][x]

            nextArtist = 0
            for a in range(len(inputs)):
                if inputs[a][1] == artist:
                    nextArtist += vars[a][x+1]

            sequence.addConstraint(currentArtist + nextArtist <= 1)
    sequence.setObjective(min_average)

    # Solves the order of songs and writes to a file
    # status = sequence.solve()
    status2 = sequence.solve(pulp.PULP_CBC_CMD())    #### For Jason and Robert
    print("Total Average: "+str(pulp.value(min_average)))    #### Across the n songs we're optimizing
    with open(Path(__file__).parent / "maximize_average_order.txt", "w") as solution:
        for x in range(len(inputs)):
            for a in range(len(inputs)):
                if vars[a][x].varValue == 1:
                    print(f"Position {x + 1}: {'$'.join(inputs[a])}")
                    solution.write(f"{'$'.join(inputs[a])}"+"\n")

if __name__ == "__main__":
    LP_select_songs(22)
    LP_order_songs_avg_score(3)