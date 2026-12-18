import{a as r,b as a}from"./chunk-WIJH3ME2.js";var e=class{constructor(){this.currentScore=0,this.previousScore=0,this.segments=[{x:10,y:10}],this.direction="none",this.velocity=0,this.gridSize=30,this.isGameOver=!1,this.foodItem={x:Math.floor(Math.random()*50),y:Math.floor(Math.random()*30)}}},t=class extends r{constructor(){super(...arguments),this.name="snake",this.author="Norbert Stachowicz",this.state=new e,this.outputSpec=`
        output:
            segments: [{ x: int, <0, 49>, y: int, <0, 29> }];
            direction: string, {'up', 'down', 'left', 'right', 'none'};
            velocity: int, <0, 75>;
            currentScore: int, <0, inf>;
            previousScore: int, <0, inf>;
            gridSize: int, <10, 30>;
            foodItem: { x: int, <0, 49>, y: int, <0, 29> };
            isGameOver: boolean;
        
        default values:
            segments: [{ x: 10, y: 10 }];
            direction: 'none';
            velocity: 0;
            currentScore: 0;
            previousScore: 0;
            gridSize: 20;
            foodItem: { x: 15, y: 15 };
            isGameOver: false;
    `,this.players=[new a(0,!0,"Player 1",{move:0},{ArrowUp:{variableName:"move",pressedValue:4,releasedValue:0},ArrowDown:{variableName:"move",pressedValue:3,releasedValue:0},ArrowLeft:{variableName:"move",pressedValue:2,releasedValue:0},ArrowRight:{variableName:"move",pressedValue:1,releasedValue:0},w:{variableName:"move",pressedValue:4,releasedValue:0},s:{variableName:"move",pressedValue:3,releasedValue:0},a:{variableName:"move",pressedValue:2,releasedValue:0},d:{variableName:"move",pressedValue:1,releasedValue:0}},"<move>: value of {0, 1, 2, 3, 4}, 0: stop, 1: right, 2: left, 3: down, 4: up;",{up:"[ARROW_UP]/[W]",down:"[ARROW_DOWN]/[S]",left:"[ARROW_LEFT]/[A]",right:"[ARROW_RIGHT]/[D]"})]}};export{e as a,t as b};
