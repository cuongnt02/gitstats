# Gitstats
A program to visualize your git repositories as simple as possible

## Motivation
So I managed to have a lot of repositories stored locally in my filesystem. But there is the need of seeing the heatmap of github on my own terminal.

Mostly the idea is to visualize the git repositories that I added on my pc locally so I can see it on my terminal everyday.

This project also works as a motivation for myself to start and make more practical - or nearly practical software and to keep going on.

## Installation

You can install this program on your local python env by using pip

``` bash 
pip install -i https://test.pypi.org/simple/ --extra-index-url https://pypi.org/simple gitstats
```

## Usage

You can add the git project by using the add option. Beware that the project path should be the root folder of the project and have the **.git** folder

``` bash
gitstats --add YOUR-GIT-PROJECT-PATH
```

Then you can run the program to visualize your repositories
``` bash
gitstats --email YOUR-EMAIL
```
