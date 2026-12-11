from grid_func import *

def gameplay(x_coord, y_coord, width, length):
    """starts and automate the game"""


    #get frame, abilities, orbs
    grid_boxes = print_cells(x_coord, y_coord, width, length)
    start_x, start_y = grid_boxes.get((2,3))[2], grid_boxes.get((2,3))[1]
    abilites = get_grid_monsters_center(grid_boxes)
    orbs = get_orbs_center(grid_boxes)
    

    pyautogui.click(start_x,start_y,clicks=2,interval=0.25)
    time.sleep(4.5)

    pyautogui.moveTo(abilites.get(3))
    pyautogui.click(abilites.get(3))
    time.sleep(4.5)

    pyautogui.moveTo(abilites.get(5))
    pyautogui.click(abilites.get(5))
    time.sleep(4.5)
    
    game_on = True
    while game_on:
        
        pyautogui.moveTo(abilites.get(0))
        pyautogui.click(abilites.get(0))
        time.sleep(4.5)

        drag_orb(orbs.get((1,0)), orbs.get((2,0)))
        game_on = end_movement(x_coord, y_coord, width, length)

        pyautogui.moveTo(abilites.get(1))
        pyautogui.click(abilites.get(1))
        time.sleep(4.5)

        drag_orb(orbs.get((1,0)), orbs.get((2,0)))
        game_on = end_movement(x_coord, y_coord, width, length)


    # click ok to finish a game
    pyautogui.click(start_x+20,start_y+20,clicks=2,interval=0.25)

def main():

    x_coord, y_coord, width, length = find_window()
    #show_grid(x_coord, y_coord, width, length)
    gameplay(x_coord, y_coord, width, length)
    


if __name__ == "__main__":
    main()
