
from pico2d import *
from state_machine import StateMachine


def space_down(e):
    return e[0] == 'INPUT' and e[1].type == SDL_KEYDOWN and e[1].key == SDLK_SPACE
def time_out(e):
    return e[0] == 'TIME_OUT'
def right_down(e):
    return e[0] == 'INPUT' and e[1].type == SDL_KEYDOWN and e[1].key == SDLK_RIGHT
def left_down(e):
    return e[0] == 'INPUT' and e[1].type == SDL_KEYDOWN and e[1].key == SDLK_LEFT
def right_up(e):
    return e[0] == 'INPUT' and e[1].type == SDL_KEYUP and e[1].key == SDLK_RIGHT
def left_up(e):
    return e[0] == 'INPUT' and e[1].type == SDL_KEYUP and e[1].key == SDLK_LEFT
def a_down(e):
    return e[0] == 'INPUT' and e[1].type == SDL_KEYDOWN and e[1].key == SDLK_a

class Idle:

    def __init__(self, boy):
        self.boy = boy
        self.wait_start_time = 0
    def enter(self,e):
        self.boy.dir = 0
        self.wait_start_time = get_time()
    def exit(self,e):
        pass

    def do(self):
        self.boy.frame = (self.boy.frame + 1) % 8
        if get_time() - self.wait_start_time >= 5:
            self.boy.state_machine.handle_state_event(('TIME_OUT', 0))


    def draw(self):
        if self.boy.face_dir == 1: # right
            self.boy.image.clip_draw(self.boy.frame * 100, 300, 100, 100, self.boy.x, self.boy.y)
        else: # face_dir == -1: # left
            self.boy.image.clip_draw(self.boy.frame * 100, 200, 100, 100, self.boy.x, self.boy.y)

class Sleep:

    def __init__(self, boy):
        self.boy = boy

    def enter(self,e):
        self.boy.dir = 0

    def exit(self,e):
        pass

    def do(self):
        self.boy.frame = (self.boy.frame + 1) % 8

    def draw(self):
        if self.boy.face_dir == 1: # right
            self.boy.image.clip_composite_draw(self.boy.frame * 100, 300, 100, 100, 3.141592/2,'', self.boy.x-25, self.boy.y-25,100,100)
        else: # face_dir == -1: # left
            self.boy.image.clip_composite_draw(self.boy.frame * 100, 200, 100, 100, -3.141592/2,'', self.boy.x-25, self.boy.y-25,100,100)

class Run:
    def __init__(self, boy):
        self.boy = boy

    def enter(self, e):
        if right_down(e) or left_up(e):
            self.boy.dir = self.boy.face_dir = 1
        elif left_down(e) or right_up(e):
            self.boy.dir = self.boy.face_dir = -1

    def exit(self,e):
        pass

    def do(self):
        self.boy.frame = (self.boy.frame + 1) % 8
        self.boy.x += self.boy.face_dir * 5

    def draw(self):
        if self.boy.face_dir == 1:  # right
            self.boy.image.clip_draw(self.boy.frame * 100, 100, 100, 100, self.boy.x, self.boy.y)
        else:  # face_dir == -1: # left
            self.boy.image.clip_draw(self.boy.frame * 100, 0, 100, 100, self.boy.x, self.boy.y)

class AUtoRun:
    def __init__(self, boy):
        self.boy = boy


    def enter(self, e):
        self.auto_run_start_time = get_time()
        self.speed = 0.01
        self.size = 100
    def exit(self,e):
        pass

    def do(self):
        if get_time() - self.auto_run_start_time >= 5:
            self.boy.state_machine.handle_state_event(('TIME_OUT', 0))
            return

        
        self.boy.frame = (self.boy.frame + 1) % 8
        self.boy.x += self.boy.face_dir * 100 * self.speed

        self.speed = self.speed + 0.001
        self.size = self.size + 3

        if self.boy.x >=800:
            self.boy.face_dir = -self.boy.face_dir
        elif self.boy.x <=0:
            self.boy.face_dir = -self.boy.face_dir



    def draw(self):
        if self.boy.face_dir == 1:  # right
            self.boy.image.clip_composite_draw(self.boy.frame * 100, 100, 100, 100,0,'', self.boy.x, self.boy.y + (self.size-100)/3,self.size,self.size)
        else:  # face_dir == -1: # left
            self.boy.image.clip_composite_draw(self.boy.frame * 100, 0, 100, 100, 0, '', self.boy.x ,
                                               self.boy.y + (self.size-100)/3, self.size, self.size)



class Boy:
    def __init__(self):
        self.x, self.y = 400, 90
        self.frame = 0
        self.face_dir = 1
        self.dir = 0
        self.image = load_image('animation_sheet.png')

        self.IDLE = Idle(self)
        self.SLEEP = Sleep(self)
        self.RUN = Run(self)
        self.AUTORUN = AUtoRun(self)
        self.state_machine = StateMachine(
            self.IDLE ,
            {
                self.SLEEP : {space_down : self.IDLE, right_down : self.RUN, left_down : self.RUN},
                self.IDLE : {a_down : self.AUTORUN, time_out : self.SLEEP, right_down : self.RUN, left_down : self.RUN, left_up : self.RUN, right_up : self.RUN},
                self.RUN :{left_up : self.IDLE, right_up : self.IDLE, right_down : self.IDLE, left_down : self.IDLE},
                self.AUTORUN :{time_out : self.IDLE, left_down : self.RUN, right_down : self.RUN}
            })

    def update(self):
        self.state_machine.update()


    def draw(self):
        self.state_machine.draw()

    def handle_event(self, event):
        self.state_machine.handle_state_event(('INPUT', event))

