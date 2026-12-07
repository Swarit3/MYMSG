#taken from github.com/Swarit3/fm/fmout.py
#and adapted to project.

#Import shit
import os
import curses
from math import ceil


#Define variables for screen and bottom text because of my incompetence to figure out how to work on a local variable across functions.
#Turns out, you can't. Not without passing it as parameter. I'm not gonna do that here.
scrnY, scrnX = 0, 0
bottomtxt = "Welcome"



def perline(stdscr, x: list, selnum: int, sp: int, hc: int = 0):
#Was supposed to be a simple function to print out list items linewise; now is the render function

	global bottomtxt
	scrnY, scrnX = stdscr.getmaxyx()
	hc+=7

	#To clean previous buffer
	stdscr.clear()



	for i in range(0,len(x)):
		#Set the background and foreground color for the entry that is to be drawn
		if os.path.isdir(x[i]):
			tc = 1
		elif os.path.isfile(x[i]):
			tc = 3
		else:
			tc = 5

		#Set background color
		if selnum == i:	#If selected, calculate bottomtxt
			bc = 1
			if bottomtxt in ["", 'hidden refresh', "$:"]:
				if os.path.isdir(x[selnum]):
					#This is just a soft attempt to see if we can get filesize or directory objects.
					#We do not want to do anything if it fails; a file manager should never fail because it failed to fetch information about a file in directory.
					try:
						bottomtxt = str(len(os.listdir(x[selnum]))) + " Items"
					except Exception:
						bottomtxt = "Directory"
				elif os.path.isfile(x[selnum]):
					try:
						bottomtxt = str(os.path.getsize(x[i])/1048576)[0:4] + "MB"
					except Exception:
						bottomtxt = "File"
				else:
					bottomtxt = "Unknown"
		else:
			bc = 0

		#If in frame of terminal, draw line.
		if i+1-sp > 0 and i-sp < scrnY-2:
			stdscr.addstr(i + 1 - sp, 0, '    '  + x[i][0:((scrnX - 7) if len(x[i]) > scrnX else len(x[i]))] + ('...' if len(x[i]) > scrnX else '') + ' '*((scrnX-len(x[i]))-4), curses.color_pair(50+tc+bc))


	stdscr.border()
	stdscr.addstr(0, 1, ('...' if len(os.getcwd())+1 > scrnX else '') + os.getcwd()[len(os.getcwd()) - scrnX + 5 if len(os.getcwd())+1 > scrnX else 0:], curses.color_pair(50+hc))
	stdscr.addstr(scrnY-1, scrnX//2 - len(bottomtxt)//2, bottomtxt, curses.color_pair(50+hc))


	stdscr.refresh()



def lblinp(txt, ran = range(32, 127)):
	#Line By Line INPut popup function
	global scrnY, scrnX, bottomtxt
	popscr = curses.newwin(4, scrnX-2, ceil(scrnY//2), 1)
	popscr.keypad(True)
	selnum = 0
	scrollpos = 0
	bottomtxt = txt
	out = str()
	while True:
		popscr.clear()
		perline(popscr, [str(txt) + out], selnum, scrollpos)
		popscr.refresh()
		scrnY, scrnX = popscr.getmaxyx()
		kinp = popscr.getch()

		if kinp in [curses.KEY_ENTER, 10, 13, 343]:
			return out

		elif kinp in [curses.KEY_BACKSPACE, 127, 8] and len(out) > 0:
			out = out[:len(out)-1]

		elif kinp in ran:
			try:
				out = out + chr(kinp)
			except TypeError:	#Triggers if user presses something not handled by chr(); like up/down or any special key
				pass #Don't wanna interrupt the user here. Let it go.



def popup(opts: list, title: str):
	global scrnY, scrnX, bottomtxt
	popscr = curses.newwin(min(len(opts)+3, scrnX), min(len(title)+4, scrnY), ceil(scrnY-len(opts))//2, ceil(scrnX-len(title))//2)
	popscr.keypad(True)
	selnum = 0
	scrollpos = 0
	bottomtxt = title
	while True:
		sizY, sizX = popscr.getmaxyx()
		perline(popscr, opts, selnum, scrollpos)
		kinp = popscr.getch()
		if kinp == curses.KEY_UP and selnum > 0:
			if selnum == scrollpos:
				scrollpos -= 1
			selnum -= 1
		elif kinp == curses.KEY_DOWN and selnum < len(opts)-1:
			if selnum == scrnY-4+scrollpos: #Don't ask why -4
				scrollpos += 1
			selnum += 1
		elif kinp in [curses.KEY_ENTER, 10, 13, 343]:
			break
		elif kinp in [curses.KEY_BACKSPACE, 8, 127]:
		    selnum = None
		    break
	bottomtxt = str()
	return selnum



def main(stdscr):
#Main program because curses is a bitch!
	#Init curses and import screen variables
	curses.curs_set(0)			#Hide Cursor
	curses.noecho()
	curses.cbreak()
	curses.start_color()		#enable color support
	stdscr.keypad(True)
	curses.use_default_colors()	#use default terminal colors. allows transparency
	global scrnY, scrnX, bottomtxt

	#Set variables
	scrollpos = 0
	selnum = 0
	scrnY, scrnX = stdscr.getmaxyx()
	hidden = True
	cdir = sorted(os.listdir(os.getcwd())) if hidden else sorted([hidden for hidden in os.listdir(os.getcwd()) if not hidden.startswith('.') ])

	#Define color pairs
	curses.init_pair(51, curses.COLOR_BLUE, -1)						#folders	unselected
	curses.init_pair(52, curses.COLOR_BLUE, curses.COLOR_WHITE)		#folders 	selected
	curses.init_pair(53, curses.COLOR_GREEN, -1)					#files 		unselected
	curses.init_pair(54, curses.COLOR_GREEN, curses.COLOR_WHITE)	#files 		selected
	curses.init_pair(57, curses.COLOR_CYAN, -1)						#headers & footers
	curses.init_pair(55, curses.COLOR_RED, -1)						#unknown 	unselected
	curses.init_pair(56, curses.COLOR_RED, curses.COLOR_WHITE)		#unknown	selected


	while True:
	#Core loop
		#Store items from current directory in a list and render them line-by-line.
		try:
			cdir = sorted(os.listdir(os.getcwd())) if hidden else sorted([hidden for hidden in os.listdir(os.getcwd()) if not hidden.startswith('.') ])
			if cdir == []:
				bottomtxt = "Directory Empty"
			elif selnum >= len(cdir):
				selnum = len(cdir) - 1
				bottomtxt = "hidden refresh"
				
		except FileNotFoundError: 
			while True:
				try:
					os.chdir("..")
					if os.path.exists(os.getcwd()):
						break
				except FileNotFoundError:
					continue
			bottomtxt = "Working directory inaccessible. Moved to {}".format(os.getcwd())
			continue

		#Draw.
		stdscr.move(0, 0)
		scrnY, scrnX = stdscr.getmaxyx()
		perline(stdscr, cdir, selnum, scrollpos)
		bottomtxt = ""


		#Key input system; To-do: Move this to a seperate function.
		kinp = stdscr.getch()


		if kinp in (ord('q'), "\x1b"):
			return None

		elif kinp == curses.KEY_UP and selnum > 0:
			if selnum == scrollpos:
				scrollpos -= 1
			selnum -= 1

		elif kinp == curses.KEY_DOWN and selnum < len(cdir)-1:
			if selnum >= scrnY-4+scrollpos: #Don't ask why -4
				scrollpos += 1
			selnum += 1

		elif kinp == curses.KEY_HOME:
			selnum, scrollpos = 0, 0

		elif kinp == curses.KEY_END:
			selnum = len(cdir) - 1
			scrollpos = selnum - (scrnY-4) if selnum+2 > scrnY else 0


		try:
		#Wrap navigating Directories in 'try' because you may not be allowed in some places. More likely on Posix based systems.
			if kinp in [curses.KEY_ENTER, 10, 13, 343] and selnum <= len(cdir):
				if os.path.isdir(cdir[selnum]):
					os.chdir(cdir[selnum])
					scrollpos = 0
					selnum = 0
				elif os.path.isfile(cdir[selnum]):
					return(os.path.abspath(cdir[selnum]))

			elif kinp in [curses.KEY_BACKSPACE, 127, 8] and os.path.exists(".."):
				try:
					#The following used to be the most CPU intensive line once. Then I learnt about inline conditions.
					selnum = sorted(os.listdir("..") if hidden else sorted([hidden for hidden in os.listdir("..") if not hidden.startswith('.') ])).index(os.path.basename(os.getcwd()))
					scrollpos = selnum - (scrnY-4) if selnum+2 > scrnY else 0 #Adjust scroll position based on selector position and screen size
				except ValueError:
					bottomtxt = "Cannot go beyond " + os.getcwd()
				os.chdir('..')
		except (PermissionError, FileNotFoundError):
			bottomtxt = "Permission Denied!"
		except IndexError:
			#I have nothing to say
			pass


		if kinp == ord('t'):
			os.chdir(lblinp("path:"))
		
		elif kinp == ord('~'):
			os.chdir(os.path.expanduser('~'))

		elif kinp == ord('h'):
			hidden = not hidden
			try:
				selnum = sorted(os.listdir(os.getcwd()) if hidden else sorted([hidden for hidden in os.listdir(os.getcwd()) if not hidden.startswith('.') ])).index(cdir[selnum])
			except ValueError:
				selnum = 0