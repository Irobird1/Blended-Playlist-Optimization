


import pulp
from pathlib import Path

def read_input1(in_file):
    return

def LP_select_songs():
    """ FIRST LP: INCLUSION
    
        Chooses a given number of songs that maximizes similarity via rym descriptors
    """
    input_fname = ""
    #read_input1(input_fname)
    PLAYLIST_LENGTH = 4

    # TEST DATA
    # Format any additional data with <songname>_<artist>_<score>
    test_data = [("The Spinning Continuous", "The Olivia Tremor Control","psychedelic, male vocalist, time, bittersweet, surreal, afterlife, cryptic, existential, mysterious, progressive, melodic, farewell, introspective, uplifting, bright, dense, abstract, nature, concept album, hazy, atmospheric, playful, hypnotic, maximalist, warm, death, warbly, suite, epic".split(",")),
                 ("Two-Headed Boy", "Neutral Milk Hotel", "passionate, poetic, cryptic, surreal, death, bittersweet, male vocalist, melodic, acoustic, love, concept album, lo-fi, raw, abstract, sentimental, noisy, history, existential, longing, sexual, melancholic, warm, psychedelic, lonely, nostalgia, grief, family, childhood, regret, literature, obsession, fuzzy, autumn, ageing, dreams, afterlife, domestic, adolescence, escapism, ghosts, macabre, leitmotif, belting, unrequited love, manhood, stream of consciousness, aviation, war, wind, anxious, funereal".split(",")),
                 ("YAMAPIKARYA!!!", "Zhnoi", "energetic, sampling, uplifting, party, quirky, happy, rhythmic, anime and manga, punchy, female vocalist, internet, chaotic, nostalgia, eclectic, manic, playful, four on the floor, complex, warm, vocal chops, psychedelic, mechanical, bittersweet, passionate, pitched-up vocals, bright, dense, futuristic, noisy, bouncy, aggressive".split(",")),
                 ("Tusk", "Fleetwood Mac", "eclectic, female vocalist, male vocalist, bittersweet, love, energetic, melodic, mellow, passionate, melancholic, manic, breakup, raw, quirky, lush, longing, cocaine, introspective, sentimental, anxious, dense, romantic, envy, drugs, warm, playful, surreal, existential, hazy, rhythmic, chaotic, bouncy, maximalist ".split(",")),
                 ("Hazel", "Far Apart", "passionate, longing, raw, melancholic, lo-fi, energetic, male vocalist, melodic, bittersweet, noisy, love, introspective, heavy, lonely, breakup, rhythmic, pessimistic, muffled, crackly, anxious, angular, dense, suicide ".split(",")),
                 ("half enough", "key vs. locket", "transgender, passionate, female vocalist, love, introspective, energetic, melancholic, bittersweet, cryptic, noisy, poetic, alienation, lonely, raw, sentimental, self-hatred, violence, pessimistic, technical, dense, melodic ".split(","))]

    test_data = [(title, artist, [d.strip() for d in descs if d.strip()]) for title, artist, descs in test_data]
    print(test_data)
    # LP definition
    include = pulp.LpProblem("include", pulp.LpMaximize)

    # Creating LP variables
    vars = []
    for var in range(len(test_data)):
        vars.append(include.add_variable(test_data[var][0]+"$"+test_data[var][1]+"$"+str(test_data[var][2]), cat=pulp.LpBinary))

    #each pair of songs... 
    shared_desc = {}
    for i in range(len(test_data)):
        for j in range(i + 1, len(test_data)):
            shared_desc[(i, j)] = len(set(test_data[i][2])&set(test_data[j][2]))
    BigM = max(shared_desc.values())

    # Now add variable to account for each pair of songs.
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
    status1 = include.solve()
    #status1 = include.solve(pulp.PULP_CBC_CMD())    #### For Jason and Robert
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

def LP_order_songs_share2():
    """ SECOND LP: ORDERING

        Sequences the chosen songs from the inclusion LP to maximize the minimum number of shared descriptors between two consecutive songs.
    """
    inputs = read_input2(Path(__file__).parent / "included_songs.txt")

    #reformats the descriptions back into lists from LP1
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

    #BigM Setup work
    BigM = 0
    for a in range(len(inputs)):
        for b in range(len(inputs)):
            if a != b:
                BigM = max(BigM, len(descriptors[a] & descriptors[b])) #Big M on intersection of descriptor lists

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
    average_score = 0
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
                    # BigM:
                    sequence.addConstraint(min_average <= shared + BigM * (1 - consecutive_pair))
    sequence.setObjective(min_average)

    # Solves the order of songs and writes to a file
    status = sequence.solve()
    #status = sequence.solve(pulp.PULP_CBC_CMD())    #### For Jason and Robert
    print("Total Average: "+str(pulp.value(average_score)))
    with open(Path(__file__).parent / "maximize_shared_order.txt", "w") as solution:
        for x in range(len(inputs)):
            for a in range(len(inputs)):
                if vars[a][x].varValue == 1:
                    print(f"Position {x + 1}: {'$'.join(inputs[a])}")    # Use x + 1 to move from 0 to 1 index
                    solution.write(f"{inputs[a][0]}${inputs[a][1]}"+"\n")





LP_select_songs()
LP_order_songs_share2()
