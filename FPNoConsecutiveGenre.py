import pandas as pd
import pulp
from pathlib import Path

def read_input1(in_file):
    df = pd.read_excel(in_file, sheet_name=2)
    songs = []
    for index, row in df.iterrows():
        song_title = str(row["Song Name"])
        song_artist = str(row["Artist"])
        song_genre = row["Genre"]
        song_rating = int(row["Rating"])
        songs.append([song_title, song_artist, song_rating, song_genre])
        print(song_title, song_artist, song_rating, song_genre)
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
    total_score = pulp.lpSum(int(data[i][2]) * vars[i] for i in range(len(data)))
    include.setObjective(total_score)

    # Solves which songs to include from given data and writes playlist to a file
    #status1 = include.solve()
    status1 = include.solve(pulp.PULP_CBC_CMD())    #### For Jason and Robert
    with open(Path(__file__).parent / "included_songs.txt", "w") as solution:
        for var in vars:
            if var.varValue == 1:
                print(var)
                with open(Path(__file__).parent / "included_songs.txt", "w") as solution:
                    for i in range(len(vars)):
                        if vars[i].varValue == 1:
                            print(vars[i])
                            solution.write(vars[i].name + "$" + str(data[i][3]) + "\n")
    print("Total Satisfaction: " + str(pulp.value(total_score)))


def read_input2(in_file):
    """ Parses input file into a list of lists """
    output = []
    fin = open(in_file, "r")
    for line in fin.read().split("\n"):
        if line:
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
    ## No consecutive genres
    genres = []
    for song in inputs:
        genre = song[3]
        if genre not in genres:
            genres.append(genre)

    for genre in genres:
        for x in range(len(inputs) - 1):
            currentGenre = 0
            for a in range(len(inputs)):
                if inputs[a][3] == genre:
                    currentGenre += vars[a][x]
            nextGenre = 0
            for a in range(len(inputs)):
                if inputs[a][3] == genre:
                    nextGenre += vars[a][x+1]

            sequence.addConstraint(currentGenre + nextGenre <= 1)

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