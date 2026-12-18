import{a as l,b as e}from"./chunk-WIJH3ME2.js";var a=class{constructor(){this.scoreRed=0,this.scoreBlue=0,this.kickoffTeam=null,this.player1X=100,this.player1Y=275,this.player1VX=0,this.player1VY=0,this.player2X=900,this.player2Y=275,this.player2VX=0,this.player2VY=0,this.ballX=500,this.ballY=275,this.ballVX=0,this.ballVY=0}},r=class extends l{constructor(){super(...arguments),this.author="Mateusz M\u0105czy\u0144ski",this.name="soccer",this.state=new a,this.outputSpec=`
        output:
            scoreRed: int, <0, inf>;
            scoreBlue: int, <0, inf>;
            player1X: float, <16, 984>;
            player1Y: float, <56, 494>;
            player1VX: float, <-2.4, 2.4>;
            player1VY: float, <-2.4, 2.4>;
            player2X: float, <16, 984>;
            player2Y: float, <56, 494>;
            player2VX: float, <-2.35, 2.35>;
            player2VY: float, <-2.35, 2.35>;
            ballX: float, <0, 1000>;
            ballY: float, <52, 498>;
            ballVX: float, <-12, 12>;
            ballVY: float, <-12, 12>;

        default values:
            scoreRed: 0;
            scoreBlue: 0;
            player1X: 100;
            player1Y: 275;
            player2X: 900;
            player2Y: 275;    
            ballX: 500;
            ballY: 275;
    `,this.players=[new e(0,!0,"Player 1",{moveX:0,moveY:0,kick:0},{w:{variableName:"moveY",pressedValue:-1,releasedValue:0},s:{variableName:"moveY",pressedValue:1,releasedValue:0},a:{variableName:"moveX",pressedValue:-1,releasedValue:0},d:{variableName:"moveX",pressedValue:1,releasedValue:0},W:{variableName:"moveY",pressedValue:-1,releasedValue:0},S:{variableName:"moveY",pressedValue:1,releasedValue:0},A:{variableName:"moveX",pressedValue:-1,releasedValue:0},D:{variableName:"moveX",pressedValue:1,releasedValue:0}," ":{variableName:"kick",pressedValue:1,releasedValue:0}},"<moveX>: -1 left, 1 right; <moveY>: -1 up, 1 down; <kick>: 1 kick",{up:"[W]",down:"[S]",left:"[A]",right:"[D]",kick:"[SPACE]"}),new e(1,!0,"Player 2",{moveX:0,moveY:0,kick:0},{ArrowUp:{variableName:"moveY",pressedValue:-1,releasedValue:0},ArrowDown:{variableName:"moveY",pressedValue:1,releasedValue:0},ArrowLeft:{variableName:"moveX",pressedValue:-1,releasedValue:0},ArrowRight:{variableName:"moveX",pressedValue:1,releasedValue:0},Enter:{variableName:"kick",pressedValue:1,releasedValue:0}},"<moveX>: -1 left, 1 right; <moveY>: -1 up, 1 down; <kick>: 1 kick",{up:"[ARROW_UP]",down:"[ARROW_DOWN]",left:"[ARROW_LEFT]",right:"[ARROW_RIGHT]",kick:"[ENTER]"})]}};export{a,r as b};
