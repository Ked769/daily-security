# FORMAT STRING 0

- **Link:** https://learn.cylabacademy.org/library/433
- **Category:** Binary Exploitation
- **Difficulty:** Easy

<!-- Only retired or always-open challenges here, never one from a competition
     that's still running. Write the flag as picoCTF{redacted}. -->

## The challenge

Can you use your knowledge of format strings to make the customers happy?

Download the binary [here](https://challenge-files.cylabacademy.net/library/c438bef003f1d2a7215ff62a09578109fd7fb540091a779944a8b47461e3fae6/format-string-0).

Download the source [here](https://challenge-files.cylabacademy.net/library/c438bef003f1d2a7215ff62a09578109fd7fb540091a779944a8b47461e3fae6/format-string-0.c).

Connect with the challenge instance here:

`nc xebec.cylabacademy.net 10368`

## How I solved it

On analyzing the code, we were able to see that the program requires a buffer overflow type attack to work, and uses strcmp to check for a valid input. On checking the working of strcmp in C, I determined that strcmp uses the null byte, '\0', as a terminator. Using the terminator and adding a bunch of additional arbitrary data, the overflow is achieved and the flag pops out.

…/2026-12-31/cylab main  ? ✗ nc xebec.cylabacademy.net 10368
Welcome to our newly-opened burger place Pico 'n Patty! Can you help the picky customers find their favorite burger?
Here comes the first customer Patrick who wants a giant bite.
Please choose from the following burgers: Breakf@st_Burger, Gr%114d_Cheese, Bac0n_D3luxe
Enter your recommendation: Breakf@st_Burger\0111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111
There is no such burger yet!

academy{redacted}

## What tripped me up

just learning how strcmp works.

## What I learned

simple binary exploit
