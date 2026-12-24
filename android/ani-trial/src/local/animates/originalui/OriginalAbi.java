package local.animates.originalui;

import java.lang.reflect.*;
import java.util.*;

/** Reflection bridge for original obfuscated ABI, resolved only against shipped DEX. */
final class OriginalAbi {
    interface Body{Object run(String method,Object[] args)throws Exception;}
    final ClassLoader loader;final Object unit;
    OriginalAbi(ClassLoader l)throws Exception{loader=l;unit=field("yx.b0","a");}
    Class<?> type(String name)throws Exception{
        switch(name){case "int":return int.class;case "long":return long.class;case "float":return float.class;case "boolean":return boolean.class;}
        return Class.forName(name,true,loader);
    }
    Object field(String name,String f)throws Exception{return type(name).getField(f).get(null);}
    Object make(String name,Object... args)throws Exception{
        List<Constructor<?>> candidates=new ArrayList<>();
        for(Constructor<?> c:type(name).getConstructors())if(c.getParameterCount()==args.length){
            Class<?>[] types=c.getParameterTypes();boolean ok=true;
            for(int i=0;i<types.length;i++)if(args[i]==null?types[i].isPrimitive():!boxed(types[i]).isInstance(args[i])){ok=false;break;}
            if(ok)candidates.add(c);
        }
        if(candidates.size()!=1)throw new NoSuchMethodException(name+" compatible constructor count "+candidates.size());
        return candidates.get(0).newInstance(args);
    }
    private Class<?> boxed(Class<?> c){if(c==int.class)return Integer.class;if(c==long.class)return Long.class;if(c==float.class)return Float.class;if(c==boolean.class)return Boolean.class;return c;}
    Method method(String owner,String method,String... params)throws Exception{Class<?>[] types=new Class<?>[params.length];for(int i=0;i<params.length;i++)types[i]=type(params[i]);return type(owner).getMethod(method,types);}
    Object call(String owner,String name,String[] params,Object... args)throws Exception{return method(owner,name,params).invoke(null,args);}
    Object function(String iface,Body body)throws Exception{
        return Proxy.newProxyInstance(loader,new Class<?>[]{type(iface)},(proxy,m,args)->{
            if(m.getDeclaringClass()==Object.class){if(m.getName().equals("hashCode"))return System.identityHashCode(proxy);if(m.getName().equals("equals"))return proxy==args[0];return "LocalOriginalAbiCallback";}
            try{return body.run(m.getName(),args==null?new Object[0]:args);}catch(InvocationTargetException e){Throwable t=e.getCause();if(t instanceof RuntimeException)throw (RuntimeException)t;throw new IllegalStateException("Original ABI callback failed",t);}
        });
    }
    Object composable(int key,String iface,Body body)throws Exception{return type("h3.e").getConstructor(int.class,boolean.class,type("yx.e")).newInstance(key,true,function(iface,body));}
    Object mutable(Object value)throws Exception{return call("x2.q","y",new String[]{"java.lang.Object"},value);}
    Object value(Object state)throws Exception{return state.getClass().getMethod("getValue").invoke(state);}
    void set(Object state,Object value)throws Exception{state.getClass().getMethod("setValue",Object.class).invoke(state,value);}
    Object eventFlow()throws Exception{
        Object channel=call("ry.a","I",new String[]{"int","jz.a","oy.c","int"},32,null,null,6);
        return make("kz.d",channel,false);
    }
    Object capability(String iface,Object initial,Body action)throws Exception{
        Object flow=call("kz.h1","c",new String[]{"java.lang.Object"},initial);
        return capabilityFromFlow(iface,flow,action);
    }
    Object capabilityFromFlow(String iface,Object flow,Body action)throws Exception{
        Object state=call("kz.h1","h",new String[]{"kz.a1"},flow),events=eventFlow();
        return function(iface,(method,args)->{switch(method){case "a":return state;case "c":return events;case "b":action.run(method,args);return null;default:throw new IllegalStateException("Unknown capability method");}});
    }
}
