import{a as t,b as a}from"./chunk-WIJH3ME2.js";var e=class{constructor(){this.playerX=185,this.playerY=570,this.playerSpeedX=0,this.playerSpeedY=0,this.gravity=.5,this.jumpPowerY=10,this.platformSpeed=2,this.movingPlatforms=0,this.score=0,this.difficulty=1,this.platforms=Array.from({length:5},(i,o)=>({x:Math.random()*800,y:o*120,directionX:0})),this.isGameStarted=!1,this.failCounter=0}},r=class extends t{constructor(){super(...arguments),this.name="happyjump",this.author="Pawe\u0142 Buczek",this.state=new e,this.outputSpec=`
      output:
        playerX: float, <0, 400>;
        playerY: float, <0, 600>;
        playerSpeedX: float, <-5, 5>;
        playerSpeedY: float, <-20, 50>;
        gravity: float, <0.5, 1>;
        jumpPowerY: float, <10, 15>;
        platformSpeed: float, <2, 6>;
        movingPlatforms: int, <0, 5>;
        score: int, <0, inf>;
        difficulty: int, <0, inf>
        platforms: [{ x: float, <0, 400>, y: float, <0, 600>, directionX: int, <-1,1> }];
        isGameStarted: boolean;
        failCounter: int, <0, inf>

      default values:
        playerX: 185;
        playerY: 570;
        playerSpeedX: 0;
        playerSpeedY: 0;
        gravity: 0.5;
        jumpPowerY: 10;
        platformSpeed: 2;
        movingPlatforms: 0
        score: 0;
        difficulty: 1;
        isGameStarted: false;
        failCounter: 0;

      const values:
        playerWidth: 30;
        playerHeight: 30;
        platformHeight: 10;
        platformWidth: 100;
    `,this.players=[new a(0,!0,"Player 1",{move:0,jump:0},{ArrowLeft:{variableName:"move",pressedValue:-1,releasedValue:0},ArrowRight:{variableName:"move",pressedValue:1,releasedValue:0}," ":{variableName:"jump",pressedValue:1,releasedValue:0}},"<move>: value of {-1, 0, 1}, -1: left, 0: stop, 1: right; <jump>:  value of {0, 1}, 0: not jump, 1: jump",{left:"[ARROW_LEFT]",right:"[ARROW_RIGHT]",jump:"[SPACE]"})]}};export{e as a,r as b};
