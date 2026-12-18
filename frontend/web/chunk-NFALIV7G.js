import{a as r,b as s}from"./chunk-WIJH3ME2.js";var e=class{constructor(){this.size=4,this.grid=[],this.score=0,this.bestScore=0,this.isGameOver=!1,this.hasWon=!1,this.grid=Array.from({length:this.size},()=>Array.from({length:this.size},()=>0))}},l=class a extends r{constructor(){super(...arguments),this.name="twozerofoureight",this.author="NAME SURNAME",this.state=new e,this.outputSpec=`
    output:
      size: int, 4;
      grid: number[4][4];
      score: int, <0, inf>;
      bestScore: int, <0, inf>;
      isGameOver: boolean;
      hasWon: boolean;

    default values:
      size: 4;
      grid: 4x4 array of 0;
      score: 0;
      bestScore: 0;
      isGameOver: false;
      hasWon: false;
  `,this.players=[new s(0,!0,"Player 1",{move:0},a.getKeyboardBindings(),"<move>: 0 none, 1 right, 2 left, 3 down, 4 up;",{up:"arrow_up or W",down:"arrow_down or S",left:"arrow_left or A",right:"arrow_right or D"})]}static getKeyboardBindings(){return{ArrowRight:{variableName:"move",pressedValue:1,releasedValue:0},ArrowLeft:{variableName:"move",pressedValue:2,releasedValue:0},ArrowDown:{variableName:"move",pressedValue:3,releasedValue:0},ArrowUp:{variableName:"move",pressedValue:4,releasedValue:0},d:{variableName:"move",pressedValue:1,releasedValue:0},a:{variableName:"move",pressedValue:2,releasedValue:0},s:{variableName:"move",pressedValue:3,releasedValue:0},w:{variableName:"move",pressedValue:4,releasedValue:0},D:{variableName:"move",pressedValue:1,releasedValue:0},A:{variableName:"move",pressedValue:2,releasedValue:0},S:{variableName:"move",pressedValue:3,releasedValue:0},W:{variableName:"move",pressedValue:4,releasedValue:0}}}};export{e as a,l as b};
