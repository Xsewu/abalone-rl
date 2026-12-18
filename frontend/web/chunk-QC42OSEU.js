import{a as t,b as e}from"./chunk-WIJH3ME2.js";var a=class{constructor(){this.leftPaddleY=0,this.rightPaddleY=0,this.leftPaddleSpeed=0,this.rightPaddleSpeed=0,this.ballX=0,this.ballY=0,this.ballSpeedX=0,this.ballSpeedY=0,this.ballSpeedMultiplier=1,this.scoreLeft=0,this.scoreRight=0}},l=class extends t{constructor(){super(...arguments),this.name="pong",this.author="Marcin Bator",this.state=new a,this.outputSpec=`
      output:
        leftPaddleY: int, <0, 600>;
        rightPaddleY: int, <0, 600>;
        leftPaddleSpeed: int, {-20, 0, 20};
        rightPaddleSpeed: int, {-20, 0, 20};
        ballX: float, <0, 1000>;
        ballY: float, <0, 600>;
        ballSpeedX: float, <-inf, inf>;
        ballSpeedY: float, <-inf, inf>;
        ballSpeedMultiplier: float, <1, inf>;
        scoreLeft: int, <0, inf>;
        scoreRight: int, <0, inf>;

      default values:
        ballX: 500;
        ballY: 300;
        leftPaddleY: 250;
        rightPaddleY: 250;
    `,this.players=[new e(0,!0,"Player 1",{move:0,start:0},{w:{variableName:"move",pressedValue:1,releasedValue:0},s:{variableName:"move",pressedValue:-1,releasedValue:0}," ":{variableName:"start",pressedValue:1,releasedValue:0}},"<move>: value of {-1, 0, 1}, -1: down, 0: stop, 1: up; <start>: value of {0, 1}, 0: not start, 1: start",{up:"[W]",down:"[S]",start:"[SPACE]"}),new e(1,!0,"Player 2",{move:0,start:0},{ArrowUp:{variableName:"move",pressedValue:1,releasedValue:0},ArrowDown:{variableName:"move",pressedValue:-1,releasedValue:0}," ":{variableName:"start",pressedValue:1,releasedValue:0}},"<move>: value of {-1, 0, 1}, -1: down, 0: stop, 1: up; <start>: value of {0, 1}, 0: not start, 1: start",{up:"[ARROW_UP]",down:"[ARROW_DOWN]",start:"[SPACE]"})]}};export{a,l as b};
