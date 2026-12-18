import{a as t,b as i}from"./chunk-WIJH3ME2.js";var e=class{constructor(){this.birdY=0,this.birdSpeedY=0,this.gravity=0,this.jumpPowerY=0,this.obstacleSpeed=0,this.score=0,this.difficulty=0,this.obstacles=Array.from({length:4},()=>({distanceX:0,centerGapY:0})),this.isGameStarted=!1,this.failCounter=0}},a=class extends t{constructor(){super(...arguments),this.name="flappybird",this.author="Pawe\u0142 Buczek",this.state=new e,this.outputSpec=`
        output:
          birdY: float, <0, 600>;
          birdSpeedY: float, <-20, 90>;
          gravity: float, <0.5, 1>;
          jumpPowerY: float, <5, 15>;
          obstacleSpeed = <2, 10>;
          score: int, <0, inf>;
          difficulty: int, <0, inf>;
          obstacles: [{distanceX: int, <-50, 1900>, centerGapyY: int <100, 500>}];
          isGameStarted: boolean;
          failCounter: int, <0, inf>

        default values:
          birdY: 300;
          birdSpeedY: 0;
          gravity: 0.5;
          jumpPowerY: 10;
          obstacleSpeed: 2;
          score: 0;
          difficulty: 1;
          isGameStarted: false;
          failCounter: 0;
      `,this.players=[new i(0,!0,"Player 1",{jump:0},{" ":{variableName:"jump",pressedValue:1,releasedValue:0}},"<jump>:  value of {0, 1}, 0: not jump, 1: jump",{jump:"[SPACE]"})]}};export{e as a,a as b};
