from board_utils import *
from solver import *

def gameplay_gintoki(x_coord, y_coord, width, length,curr_board):
    """starts and automate the game"""

    #get frame, abilities, orbs
    grid_boxes = print_cells(x_coord, y_coord, width, length)
    start_x, start_y = grid_boxes.get((2,3))[2], grid_boxes.get((2,3))[1]
    abilites = get_grid_monsters_center(grid_boxes)
    orbs = get_orbs_center(grid_boxes)
    
    pyautogui.click(start_x,start_y,clicks=2,interval=0.1)
    time.sleep(4.5)
    end_movement(x_coord, y_coord, width, length)

    game_on = True
    while game_on:
        
        print("thinking")
        abilitesTF = curr_board.update_abs_availability()
        print(abilitesTF)
        
        if abilitesTF[3] == True:
            pyautogui.moveTo(abilites.get(3))
            time.sleep(0.3)
            pyautogui.click(abilites.get(3)[0], abilites.get(3)[1],clicks=2, interval=0.1)
            time.sleep(3.8) #ability banner time
        if abilitesTF[5] == True:
            pyautogui.moveTo(abilites.get(5))
            time.sleep(0.3)
            pyautogui.click(abilites.get(5)[0], abilites.get(5)[1],clicks=2, interval=0.1)
            time.sleep(3.8) #ability banner time

        
        if check_awak_lock(x_coord, y_coord, width, length):
            # click ability 
            pyautogui.moveTo(abilites.get(4))
            time.sleep(0.3)
            pyautogui.click(abilites.get(4)[0], abilites.get(4)[1],clicks=2, interval=0.1)
            print("clicked")
            time.sleep(3.8) #ability banner time
                        
        
        # Check the first two slot and see which one is available (attack)
        if any(abilitesTF[0:2]):
            for i in range(0,2):
                if abilitesTF[i] == True:
                    # click ability 
                    pyautogui.moveTo(abilites.get(i))
                    time.sleep(0.2)
                    pyautogui.click(abilites.get(i)[0], abilites.get(i)[1],clicks=2, interval=0.1)
                    print("clicked")
                    time.sleep(3) #ability banner time

                    # drag orb
                    drag_orb(orbs.get((1,0)), orbs.get((2,0)))
                    time.sleep(2) # combo needs time
                    game_on = end_movement(x_coord, y_coord, width, length)
                    break
        else:
            if abilitesTF[4] == True:
                pyautogui.moveTo(abilites.get(4))
                time.sleep(0.2)
                pyautogui.click(abilites.get(4)[0], abilites.get(4)[1],clicks=2, interval=0.1)
                print("clicked")
                time.sleep(3) #ability banner time

                # drag orb
                drag_orb(orbs.get((1,0)), orbs.get((5,0)))
                time.sleep(2) # combo needs time
                game_on = end_movement(x_coord, y_coord, width, length)
            else:
                # drag orb
                drag_orb(orbs.get((1,0)), orbs.get((5,0)))
                time.sleep(2) # combo needs time
                game_on = end_movement(x_coord, y_coord, width, length)


def gameplay_rainbow(x_coord, y_coord, width, length,curr_board):

    #get frame, abilities, orbs
    grid_boxes = print_cells(x_coord, y_coord, width, length)
    start_x, start_y = grid_boxes.get((2,3))[2], grid_boxes.get((2,3))[1]
    abilites = get_grid_monsters_center(grid_boxes)
    orbs = get_orbs_center(grid_boxes)
    
    # for i in [1,3,0,4,5,2]:
    #     pyautogui.moveTo(abilites.get(i))
    #     time.sleep(0.3)
    #     pyautogui.click(abilites.get(i)[0], abilites.get(i)[1],clicks=2, interval=0.1)
    #     time.sleep(3.8) #ability banner time

    game_on = True
    while game_on:
        print("thinking")
        abilitesTF = curr_board.update_abs_availability()
        print(abilitesTF)

        if check_awak_lock(x_coord, y_coord, width, length):
            # click ability 
            pyautogui.moveTo(abilites.get(1))
            time.sleep(0.3)
            pyautogui.click(abilites.get(1)[0], abilites.get(1)[1],clicks=2, interval=0.1)
            print("clicked")
            time.sleep(3.8) #ability banner time

        change_board = [abilitesTF[0]] + abilitesTF[4:6]
        cb = [0,4,5]
        if any(change_board):
            for i in range(len(change_board)):
                if change_board[i] == True:
                    print("k")
                    pyautogui.moveTo(abilites.get(cb[i]))
                    time.sleep(0.3)
                    pyautogui.click(abilites.get(cb[i])[0], abilites.get(cb[i])[1],clicks=2, interval=0.1)
                    time.sleep(4.5) #ability banner time
                    break

        curr_board.scan_orbs()
        root, path, grid, score = beam_search(curr_board)
        print(score)
        #grid_to_image(grid)
        drag_path(root,path,curr_board.grid)
        time.sleep(4)
        game_on = end_movement(x_coord, y_coord, width, length)
        
        

def main():

    curr = board()
    root, path, grid, score = beam_search(curr)
    #gameplay_gintoki(curr.x, curr.y, curr.w, curr.l,curr)
    gameplay_rainbow(curr.x, curr.y, curr.w, curr.l,curr)
    
if __name__ == "__main__":
    main()
