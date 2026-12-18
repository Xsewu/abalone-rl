import{a,b as r}from"./chunk-WIJH3ME2.js";var e=class{constructor(){this.score=0,this.isGameOver=!1,this.ballX=0,this.ballY=.5,this.ballZ=0,this.ballVY=0,this.boostTimer=0,this.upcomingTrack=[]}},t=class extends a{constructor(){super(...arguments),this.name="ballfall",this.author="Mateusz M\u0105czy\u0144ski",this.state=new e,this.outputSpec=`
  output:
    score: int, <0, inf>;
    ballX: float, <-5.0, 5.0>;
    ballY: float, <-5.0, 5.0>;
    ballZ: float, <0, inf>;
    ballVY: float, <-2.0, 1.0>;
    boostTimer: int, <0, 30>;
    isGameOver: boolean;
    upcomingTrack: array of 3 objects {
      zStart: float, <-10.0, inf>;
      zEnd: float, <0.0, inf>;
      xOffset: float, <-2.0, 2.0>;
      isRamp: boolean;
      obstacles: array of {x: float, <-2.0, 2.0>, z: float, <0.0, inf>};
      boostPads: array of {x: float, <-2.0, 2.0>, z: float, <0.0, inf>};
    };
  `,this.players=[new r(0,!0,"Player 1",{move:0,restart:0},{ArrowLeft:{variableName:"move",pressedValue:-1,releasedValue:0},ArrowRight:{variableName:"move",pressedValue:1,releasedValue:0},a:{variableName:"move",pressedValue:-1,releasedValue:0},d:{variableName:"move",pressedValue:1,releasedValue:0},A:{variableName:"move",pressedValue:-1,releasedValue:0},D:{variableName:"move",pressedValue:1,releasedValue:0},Enter:{variableName:"restart",pressedValue:1,releasedValue:0}},"<move>: -1 left, 1 right; <restart>: 1 restart;",{left:"[\u2190/A]",right:"[\u2192/D]",restart:"[ENTER]"})]}};export{e as a,t as b};
