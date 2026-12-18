import{a as s,b as r}from"./chunk-WIJH3ME2.js";var a=class{constructor(){this.playerX=0,this.playerZ=0,this.score=0,this.highestZ=0,this.isGameOver=!1,this.moveCooldown=0,this.isMoving=!1,this.lanes=[],this.nextObstacleId=0,this.deathReason="";for(let e=-7;e<15;e++)this.lanes.push({z:e,type:e<=0?"grass":"road",obstacles:[]})}},t=class extends s{constructor(){super(...arguments),this.author="Norbert Mazur",this.name="crossyroad",this.state=new a,this.outputSpec=`
  output:
    playerX: int, <-8, 12>;
    playerZ: int, <0, inf>;
    score: int, <0, inf>;
    highestZ: int, <0, inf>;
    isGameOver: boolean;
    deathReason: string;
    lanes: array;

  default values:
    playerX: ${this.state.playerX};
    playerZ: ${this.state.playerZ};
    score: ${this.state.score};
    highestZ: ${this.state.highestZ};
    isGameOver: ${this.state.isGameOver};
    deathReason: '';
    lanes: [...];
  `,this.players=[new r(0,!0,"Player 1",{move:0,action:0},{ArrowUp:{variableName:"move",pressedValue:1,releasedValue:0},ArrowDown:{variableName:"move",pressedValue:2,releasedValue:0},ArrowLeft:{variableName:"move",pressedValue:3,releasedValue:0},ArrowRight:{variableName:"move",pressedValue:4,releasedValue:0},w:{variableName:"move",pressedValue:1,releasedValue:0},s:{variableName:"move",pressedValue:2,releasedValue:0},a:{variableName:"move",pressedValue:3,releasedValue:0},d:{variableName:"move",pressedValue:4,releasedValue:0}," ":{variableName:"action",pressedValue:1,releasedValue:0},Enter:{variableName:"action",pressedValue:1,releasedValue:0}},`<move>: value of {1: forward/up, 2: backward/down, 3: left, 4: right, 0: idle};
      <action>: value of {1: action, 0: idle};`,{up:"[W]/[\u2191]",down:"[S]/[\u2193]",left:"[A]/[\u2190]",right:"[D]/[\u2192]",restart:"[SPACE] / [ENTER]"})]}};export{a,t as b};
