import pandas as pd
import pulp
from pathlib import Path

def read_input1(in_file):
    df = pd.read_excel(in_file, sheet_name = 2)

    needed_data = df[["Song Name", "Artist", "Genres", "Score"]]

    songs = []
    for row in needed_data.values:
        song_parts = []
        song_title = str(row[0]).strip()
        song_artist = str(row[1]).strip()
        song_genres = str(row[2]).strip()
        song_score = row[3]
        song_parts.append(song_title)
        song_parts.append(song_artist)
        song_parts.append(song_genres)
        song_parts.append(song_score)
        songs.append(song_parts)
    return songs

def LP_select_songs(playlistLength):
    """ FIRST LP: INCLUSION
    
        Chooses a given number of songs that maximizes similarity via rym GENRES
    """
    input_fname = Path(__file__).parent / "CSCI-2907 Music Optimization Survey (Responses).xlsx"
    data = read_input1(input_fname)
    PLAYLIST_LENGTH = playlistLength

    # data = [(title, artist, [d.strip() for d in descs if d.strip()], score) for title, artist, descs, score in data]
    data = [(title, artist, genre, score) for title, artist, genre, score in data]

    # LP definition
    include = pulp.LpProblem("include", pulp.LpMaximize)

    # Creating LP variables
    vars = []
    for var in range(len(data)):
        vars.append(include.add_variable(data[var][0]+"$"+data[var][1]+"$"+str(data[var][2]), cat=pulp.LpBinary))

    # Each pair of songs
    shared_desc = {}
    for i in range(len(data)):
        for j in range(i + 1, len(data)):
            shared_desc[(i, j)] = len(set(data[i][2])&set(data[j][2]))
    BIG_M_GENRES = max(shared_desc.values())    #### Setting BigM to be largest number of shared genres

    # Now add variable to account for each pair of songs
    pair_score = {}
    for i in range(len(data)):
        for j in range(i + 1, len(data)):
            pair_score[(i, j)] = include.add_variable(f"pair_{i}_{j}", 0)

    # Setting max number of songs allowed
    total_songs = pulp.lpSum(vars)
    include.addConstraint(total_songs == PLAYLIST_LENGTH)

    #BigM to add constraints on each pair of songs (i,j)
    for i in range(len(data)):
        for j in range(i + 1, len(data)):
            include.addConstraint(pair_score[(i, j)] <= shared_desc[(i, j)])
            include.addConstraint(pair_score[(i, j)] <= BIG_M_GENRES * vars[i])      
            include.addConstraint(pair_score[(i, j)] <= BIG_M_GENRES * vars[j])      

    # Setting objective: maximizing the shared genres among each pair of songs
    total_score = pulp.lpSum(pair_score.values())
    include.setObjective(total_score)

    # Solves which songs to include from given data and writes playlist to a file
    # status = include.solve()
    status = include.solve(pulp.PULP_CBC_CMD())    #### For Jason and Robert
    with open(Path(__file__).parent / "included_songs_mg.txt", "w") as solution:
        for var in vars:
            if var.varValue == 1:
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

def LP_order_songs_share2():
    """ SECOND LP: ORDERING

        Sequences the chosen songs from the inclusion LP to maximize the minimum number of shared GENRES between two consecutive songs.
    """
    inputs = read_input2(Path(__file__).parent / "included_songs_mg.txt")

    # Reformats the genres back into lists from LP1
    genres = []
    for a in range(len(inputs)):
        genres.append(set(inputs[a][2].split(",")))
        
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

    # Set BigM to be the largest number of shared genres
    BIG_M_GENRES = 0
    for a in range(len(inputs)):
        for b in range(len(inputs)):
            if a != b:
                BIG_M_GENRES = max(BIG_M_GENRES, len(genres[a] & genres[b])) #Big M on intersection of descriptor lists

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

                    # shared = number of shared genres for each pair
                    shared = len(genres[a] & genres[b])
                    # BigM
                    sequence.addConstraint(min_average <= shared + BIG_M_GENRES * (1 - consecutive_pair))
    sequence.setObjective(min_average)

    # Solves the order of songs and writes to a file
    # status = sequence.solve()
    status = sequence.solve(pulp.PULP_CBC_CMD())    #### For Jason and Robert
    print("Total Average: "+str(pulp.value(min_average)))
    with open(Path(__file__).parent / "maximize_shared_order_g_multi.txt", "w") as solution:
        for x in range(len(inputs)):
            for a in range(len(inputs)):
                if vars[a][x].varValue == 1:
                    print(f"Position {x + 1}: {'$'.join(inputs[a])}")    # Use x + 1 to move from 0 to 1 index
                    solution.write(f"{inputs[a][0]}${inputs[a][1]}"+"\n")

LP_select_songs(4)
LP_order_songs_share2()
