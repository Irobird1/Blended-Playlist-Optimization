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
    
        Chooses a given number of songs that maximizes similarity via rym descriptors
    """
    input_fname = "CSCI-2907 Music Optimization Survey (Responses).xlsx"
    data = read_input1(input_fname)
    PLAYLIST_LENGTH = playlistLength
    ## TODO get proper information for songs and then make sure indexing is correct below
    ## TODO as in make sure that the stuff below, when creating LP variables, properly includes it
    ## TODO I think it worthwhile to keep happiness score so that we only retain 4s and 5s (can add as a constraint)

    # TEST DATA
    # Format any additional data with <songname>_<artist>_<score>
    test_data = [("The Spinning Continuous", "The Olivia Tremor Control","psychedelic, male vocalist, time, bittersweet, surreal, afterlife, cryptic, existential, mysterious, progressive, melodic, farewell, introspective, uplifting, bright, dense, abstract, nature, concept album, hazy, atmospheric, playful, hypnotic, maximalist, warm, death, warbly, suite, epic".split(",")),
                 ("Two-Headed Boy", "Neutral Milk Hotel", "passionate, poetic, cryptic, surreal, death, bittersweet, male vocalist, melodic, acoustic, love, concept album, lo-fi, raw, abstract, sentimental, noisy, history, existential, longing, sexual, melancholic, warm, psychedelic, lonely, nostalgia, grief, family, childhood, regret, literature, obsession, fuzzy, autumn, ageing, dreams, afterlife, domestic, adolescence, escapism, ghosts, macabre, leitmotif, belting, unrequited love, manhood, stream of consciousness, aviation, war, wind, anxious, funereal".split(",")),
                 ("YAMAPIKARYA!!!", "Zhnoi", "energetic, sampling, uplifting, party, quirky, happy, rhythmic, anime and manga, punchy, female vocalist, internet, chaotic, nostalgia, eclectic, manic, playful, four on the floor, complex, warm, vocal chops, psychedelic, mechanical, bittersweet, passionate, pitched-up vocals, bright, dense, futuristic, noisy, bouncy, aggressive".split(",")),
                 ("Tusk", "Fleetwood Mac", "eclectic, female vocalist, male vocalist, bittersweet, love, energetic, melodic, mellow, passionate, melancholic, manic, breakup, raw, quirky, lush, longing, cocaine, introspective, sentimental, anxious, dense, romantic, envy, drugs, warm, playful, surreal, existential, hazy, rhythmic, chaotic, bouncy, maximalist ".split(",")),
                 ("Hazel", "Far Apart", "passionate, longing, raw, melancholic, lo-fi, energetic, male vocalist, melodic, bittersweet, noisy, love, introspective, heavy, lonely, breakup, rhythmic, pessimistic, muffled, crackly, anxious, angular, dense, suicide ".split(",")),
                 ("half enough", "key vs. locket", "transgender, passionate, female vocalist, love, introspective, energetic, melancholic, bittersweet, cryptic, noisy, poetic, alienation, lonely, raw, sentimental, self-hatred, violence, pessimistic, technical, dense, melodic ".split(","))]

    test_data = [(title, artist, [d.strip() for d in descs if d.strip()]) for title, artist, descs in test_data]

    # LP definition
    include = pulp.LpProblem("include", pulp.LpMaximize)

    # Creating LP variables
    ## Song variable
    vars = []
    for var in range(len(test_data)):
        vars.append(include.add_variable(test_data[var][0]+"$"+test_data[var][1]+"$"+str(test_data[var][2]), cat=pulp.LpBinary))
    
    ## Pair of song variables
    ### Number of shared descriptors
    shared_desc = {}
    for i in range(len(test_data)):
        for j in range(i + 1, len(test_data)):
            shared_desc[(i, j)] = len(set(test_data[i][2])&set(test_data[j][2]))
    BigM = max(shared_desc.values())
    ### Pair variables
    pair_score = {}
    for i in range(len(test_data)):
        for j in range(i + 1, len(test_data)):
            pair_score[(i, j)] = include.add_variable(f"pair_{i}_{j}", 0)

    # Setting max number of songs allowed
    total_songs = pulp.lpSum(vars)
    include.addConstraint(total_songs == PLAYLIST_LENGTH)

    #BigM to add constraints on each pair of songs (i,j)
    for i in range(len(test_data)):
        for j in range(i + 1, len(test_data)):
            include.addConstraint(pair_score[(i, j)] <= shared_desc[(i, j)])
            include.addConstraint(pair_score[(i, j)] <= BigM * vars[i])      
            include.addConstraint(pair_score[(i, j)] <= BigM * vars[j])      

    # Setting objective: maximizing the shared descriptions among each pair of songs
    total_score = pulp.lpSum(pair_score.values())
    include.setObjective(total_score)

    # Solves which songs to include from given data and writes playlist to a file
    #status = include.solve()
    status = include.solve(pulp.PULP_CBC_CMD())    #### For Jason and Robert
    with open(Path(__file__).parent / "included_songs_md.txt", "w") as solution:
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

def LP_order_songs_share2():
    """ SECOND LP: ORDERING

        Sequences the chosen songs from the inclusion LP to maximize the minimum number of shared descriptors between two consecutive songs.
    """
    inputs = read_input2(Path(__file__).parent / "included_songs_md.txt")

    # Reformats the descriptors back into lists from LP1
    descriptors = []
    for a in range(len(inputs)):
        descriptors.append(set(inputs[a][2].split(",")))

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

    # Set BigM to be largest number of shared descriptors
    BIG_M = 0
    for a in range(len(inputs)):
        for b in range(len(inputs)):
            if a != b:
                BIG_M = max(BIG_M, len(descriptors[a] & descriptors[b]))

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

                    # shared = number of shared descriptors for each pair
                    shared = len(descriptors[a] & descriptors[b])
                    # BigM
                    sequence.addConstraint(min_average <= shared + BIG_M * (1 - consecutive_pair))
    sequence.setObjective(min_average)

    # Solves the order of songs and writes to a file
    #status = sequence.solve()
    status = sequence.solve(pulp.PULP_CBC_CMD())    #### For Jason and Robert
    print("Total Average: "+str(pulp.value(min_average)))
    with open(Path(__file__).parent / "maximize_shared_order.txt", "w") as solution:
        for x in range(len(inputs)):
            for a in range(len(inputs)):
                if vars[a][x].varValue == 1:
                    print(f"Position {x + 1}: {'$'.join(inputs[a])}")    # Use x + 1 to move from 0 to 1 index
                    solution.write(f"{inputs[a][0]}${inputs[a][1]}"+"\n")


LP_select_songs(4)
LP_order_songs_share2()